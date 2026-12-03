import hashlib
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from publishing.zernio import paired, publish
from publishing.zernio.manifest import WorkflowError, metadata

class PairedPublisherTest(TestCase):
    def setUp(self):
        brief = json.loads(Path("videos/r32-29-for-29/publishing.json").read_text())
        self.request = {"scheduled_for":"2099-01-01T20:00:00+00:00","approval":"publish-to-tiktok-and-youtube",
                        "consents":dict.fromkeys(("previewedBothCuts","expressPostingConsent","musicUsageConfirmation"),True),
                        "tiktokMusic":{"country":"GB","musicSoundId":"7496462636009506833","musicSoundVolume":15,
                                       "videoOriginalSoundVolume":100},"destinations":{}}
        self.media={}
        for index,(platform,label) in enumerate([("tiktok","TikTok-clean"),("youtube","Shorts-scored")],1):
            data = b"0000ftypavc1"+platform.encode()
            self.media[platform]=data
            video={"member":f"Yub-008-R32-{label}.mp4","bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}
            self.request["destinations"][platform]={"source":{"artifact_id":index},"production":{
                "version":1,"episode":"r32-29-for-29","video":video,"publish":metadata(brief)}}
        self.folder=TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.req=Path(self.folder.name)/"request.json"
        self.post=None
        self.reserved=set()
        self.created=0
        self.identity={"tiktok":"1"*24,"youtube":"2"*24}
        def mockfn(name,**kwargs):
            p=patch.object(publish,name,**kwargs)
            self.addCleanup(p.stop)
            return p.start()
        self.lookup=mockfn("find_post",side_effect=lambda digest:self.post)
        mockfn("prepare_post",side_effect=lambda meta:{"platforms":[{"platform":k,"accountId":v} for k,v in self.identity.items()]})
        self.query=mockfn("query",return_value={"tracks":[{"title":"track","id":"7496462636009506833"}]})
        def files(source,manifest,temp):
            key=next(p for p in self.media if self.request["destinations"][p]["source"]==source)
            path=temp/manifest["video"]["member"]
            path.write_bytes(self.media[key])
            return path
        mockfn("video_file",side_effect=files)
        self.upload=mockfn("upload",side_effect=lambda p:"https://example.org/"+p.name)
        self.api=mockfn("api",side_effect=self.provider)
        env=patch.dict(os.environ,{"APPROVED_COMMIT":"1"*40})
        env.start()
        self.addCleanup(env.stop)

    def provider(self,base,path,**args):
        body=args["payload"]
        if path=="/git/refs":
            if body["ref"] in self.reserved:
                return None
            self.reserved.add(body["ref"])
            return {"ref":body["ref"]}
        if path=="/tools/validate/post":
            return {"valid":True}
        self.assertEqual(path,"/posts")
        self.created+=1
        self.post={"_id":"a"*24,"status":"scheduled","scheduledFor":body["scheduledFor"],"platforms":[
            dict(p,status="pending") for p in body["platforms"]]}
        return {"post":self.post}

    def run_request(self):
        self.req.write_text(json.dumps(self.request))
        publish.schedule(self.req)

    def test_two_cuts_and_idempotent_repeat(self):
        self.run_request()
        destinations=self.post["platforms"]
        self.assertIn("TikTok-clean",destinations[0]["customMedia"][0]["url"])
        self.assertIn("Shorts-scored",destinations[1]["customMedia"][0]["url"])
        self.assertEqual(destinations[0]["platformSpecificData"]["musicSoundInfo"]["musicSoundVolume"],15)
        self.run_request()
        self.assertEqual(self.created,1)

    def test_partial_failure_and_uncertain_readback_do_not_recreate(self):
        self.run_request()
        self.post["platforms"][1]["status"]="failed"
        with self.assertRaises(WorkflowError):
            self.run_request()
        self.post=None
        with self.assertRaises(WorkflowError):
            self.run_request()
        self.assertEqual(self.created,1)
        self.assertEqual(self.upload.call_count,2)

    def test_hash_and_consent(self):
        self.media["youtube"]+=b"wrong"
        with self.assertRaises(WorkflowError):
            self.run_request()
        self.assertFalse(self.reserved)
        self.request["consents"]["musicUsageConfirmation"]=False
        with self.assertRaises(WorkflowError):
            self.run_request()
        self.upload.assert_not_called()

    def test_ineligible_and_existing_legacy_post(self):
        self.query.return_value={}
        with self.assertRaises(WorkflowError):
            self.run_request()
        self.lookup.side_effect=[None,{"status":"published"}]
        with self.assertRaises(WorkflowError):
            self.run_request()
        self.api.assert_not_called()

    def test_mismatched_manifest_or_destination(self):
        self.request["destinations"]["youtube"]["production"]["publish"]["youtube"]["title"]="Mismatch"
        with self.assertRaises(WorkflowError):
            self.run_request()
        self.api.assert_not_called()

    def test_ambiguous_and_unsupported_mix(self):
        self.request["production"]=self.request["destinations"]["tiktok"]["production"]
        with self.assertRaises(WorkflowError):
            self.run_request()
        del self.request["production"]
        self.request["tiktokMusic"]["musicSoundVolume"]=100
        with self.assertRaises(WorkflowError):
            self.run_request()
        self.api.assert_not_called()
