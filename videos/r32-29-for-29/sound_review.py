"""Inspect the exact native preview separately and summarize account timing evidence."""
import subprocess
import tempfile
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

import numpy as np
from scipy.signal import correlate, find_peaks
from publishing.zernio.publish import ZERNIO, WorkflowError, account_id, query

def preview_timing(url):
    # Public provider preview URL only. No account authorization sent to the media host.
    if not isinstance(url,str) or urlsplit(url).scheme != "https":
        print("Native excerpt preview unavailable.")
        return
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"excerpt"
        with urllib.request.urlopen(url,timeout=12) as response:
            material=response.read(8_000_001)
        if len(material)>8_000_000:
            print("Native excerpt exceeds preview size budget.")
            return
        path.write_bytes(material)
        data=subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-t","20","-ac","1","-ar","8000","-f","f32le","-"],stderr=subprocess.DEVNULL)
    pcm=np.frombuffer(data,dtype="<f4")
    # Spectral flux at 100 Hz, followed by a tempo-range autocorrelation.
    frames=np.lib.stride_tricks.sliding_window_view(pcm,512)[::80]
    spectrum=np.log1p(20*np.abs(np.fft.rfft(frames*np.hanning(512))))
    flux=np.maximum(np.diff(spectrum,axis=0),0).mean(axis=1)
    peaks,_=find_peaks(flux,distance=14,prominence=np.percentile(flux,75)*.5)
    signal=flux-flux.mean()
    ac=correlate(signal,signal)[len(signal)-1:]
    lag=int(np.argmax(ac[33:88]))+33
    print("Native excerpt duration analysed",round(len(pcm)/8000,2),"seconds. Estimated pulse BPM",round(6000/lag,1),
          "autocorrelation",round(float(ac[lag]/ac[0]),2),"opening onset seconds",np.round((peaks[:8]*.01)+.032,2).tolist())

for platform,handle in (("tiktok","yub_cars"),("youtube","Yub_cars")):
    try:
        account=account_id(platform,handle)
        rows=query(ZERNIO,"/analytics/best-time",accountId=account,platform=platform).get("slots") or []
        print(platform,"Thursday observations",[{k:r.get(k) for k in ("hour","avg_engagement","post_count")} for r in rows if r.get("day_of_week")==3])
        print(platform,"observed slots",len(rows))
    except WorkflowError as exc:
        print(platform,"timing evidence unavailable",exc)
    if platform=="tiktok":
        tracks=query(ZERNIO,f"/accounts/{account}/tiktok/commercial-music",countryCode="GB").get("tracks",[])
        for track in tracks:
            clip=track.get("clip") or track
            if str(clip.get("id"))=="7496462636009506833":
                print("GB",track.get("rank"),track.get("name"),track.get("artist"))
                try:
                    preview_timing(clip.get("previewUrl"))
                except (OSError,ValueError,subprocess.CalledProcessError):
                    print("Native preview unavailable for acoustic analysis.")
                break
