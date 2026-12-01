import {NodeIO} from '@gltf-transform/core';
import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {MeshoptDecoder} from 'meshoptimizer';
import {createRequire} from 'node:module';
import fs from 'node:fs';
import sharp from 'sharp';
const require=createRequire(import.meta.url);
const factory=require(process.argv[4]);
const basis=await factory({wasmBinary:fs.readFileSync(process.argv[5])});
basis.initializeBasis();
await MeshoptDecoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder});
const doc=await io.read(process.argv[2]);
for(const tex of doc.getRoot().listTextures()) {
    if(tex.getMimeType()!=='image/ktx2') continue;
    const k=new basis.KTX2File(tex.getImage());
    if(!k.isValid()||!k.startTranscoding()) throw Error('KTX2 transcode failed');
    const width=k.getWidth(),height=k.getHeight();
    const pixels=new Uint8Array(k.getImageTranscodedSizeInBytes(0,0,0,13));
    if(!k.transcodeImage(pixels,0,0,0,13,0,-1,-1)) throw Error('KTX2 decode failed');
    tex.setImage(await sharp(pixels,{raw:{width,height,channels:4}}).png().toBuffer()).setMimeType('image/png');
    k.close(); k.delete();
}
for(const ext of doc.getRoot().listExtensionsUsed()) {
    if(['EXT_meshopt_compression','KHR_texture_basisu'].includes(ext.extensionName)) ext.dispose();
}
await io.write(process.argv[3],doc);
