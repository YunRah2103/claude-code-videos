"""Fetch public author sources with pinned byte verification, without redistributing meshes."""
import argparse
import hashlib
import gzip
import zlib
from html import unescape
from pathlib import Path
import re
from urllib.request import Request, urlopen

MODEL_SHA='f49898d5677fd2efd4f878bfcc287cdf7835a7c260351a447d5018f9c9dd4903'
CREW_SHA='edf01d4fef326d4ea43dae9ed435ac84a58797a1659286bb201113ec94c14123'
PAGE='https://www.mediafire.com/file/3wd7obr9jy8ocg7/013_94_mclaren_f1_wwc.zip/file'


def get(url):
    return urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=90)


def download(url,path,digest):
    if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest()==digest:
        return
    part=path.with_suffix(path.suffix+'.part')
    try:
        with get(url) as src,part.open('wb') as dest:
            while chunk:=src.read(1024*1024):dest.write(chunk)
        if hashlib.sha256(part.read_bytes()).hexdigest()!=digest:
            raise ValueError('Author source checksum mismatch')
        part.replace(path)
    finally:
        part.unlink(missing_ok=True)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('out',type=Path)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    model=args.out/'013_94_mclaren_f1_wwc.zip'
    if not model.exists() or hashlib.sha256(model.read_bytes()).hexdigest()!=MODEL_SHA:
        with get(PAGE) as response:
            body=response.read()
            encoding=response.headers.get('Content-Encoding','')
        if hashlib.sha256(body).hexdigest()==MODEL_SHA:
            model.write_bytes(body)
        else:
            if encoding=='gzip' or body[:2]==b'\x1f\x8b':
                body=gzip.decompress(body)
            elif encoding=='deflate':
                body=zlib.decompress(body)
            html=body.decode('utf-8')
            links=re.findall(r'href=[\"\'](https://download[^\"\']+)[\"\']',html)
            if not links:raise ValueError('The author download page did not expose a model download')
            download(unescape(links[0]),model,MODEL_SHA)
    download('https://tevy.dev/models/pit-crew/v1/lod0.glb',args.out/'pit-crew.glb',CREW_SHA)
    print('Verified public McLaren and crew sources')

if __name__=='__main__':main()
