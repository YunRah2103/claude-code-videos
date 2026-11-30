"""Reusable presenter controls. Angles are radians, positions are metres."""
import math
from pathlib import Path

import bpy
from mathutils import Vector

MASTER = Path(__file__).with_name("yub-presenter.blend")
COLLECTION = "YUB Presenter"
GESTURES = {
    "Rest": ((-.24,-.04,.85),(.24,-.04,.85),0,0),
    "Point at car": ((-.27,-.12,.88),(.24,-.38,1.07),.20,.32),
    "Inspect interior": ((-.23,-.21,1.02),(.18,-.42,.91),.53,.26),
    "Hold document": ((-.17,-.42,1.11),(.18,-.42,1.10),.03,.42),
    "React in disbelief": ((-.36,-.25,1.21),(.36,-.26,1.23),-.06,-.12),
    "Step back": ((-.29,-.20,1.04),(.27,-.20,1.01),.04,.05),
    "Turn to camera": ((-.24,-.04,.85),(.24,-.04,.85),0,0),
}


def append():
    with bpy.data.libraries.load(str(MASTER), link=False) as (source, target):
        target.collections = [COLLECTION]
    collection = target.collections[0]
    if collection is None:
        raise ValueError(f"{COLLECTION} missing from {MASTER}")
    bpy.context.scene.collection.children.link(collection)
    return controls(collection)


def controls(collection):
    return {obj.name.removeprefix("YUB | "): obj for obj in collection.objects if obj.type == "EMPTY"}


def ease(value):
    t = min(1,max(0,value))
    return t*t*(3-2*t)


def mix(a,b,t):
    return a+(b-a)*t


def aim_bone(obj, direction):
    obj.rotation_euler = direction.to_track_quat("-Z","Y").to_euler()


def reach(chain, side, target, curl, point):
    upper = chain["Upper arm."+side]
    fore = chain["Forearm."+side]
    hand = chain["Hand."+side]
    spine = chain["Spine"]
    origin = chain["Pelvis"].location + spine.location
    shoulder = upper.location
    # Solve in spine space. The elbow pole stays behind and outside the hand.
    local_target = spine.rotation_euler.to_matrix().inverted() @ (Vector(target)-origin)
    vector = local_target-shoulder
    length = min(.501,max(.060,vector.length))
    axis = vector.normalized()
    pole = Vector((-.36 if side=="L" else .36,.66,-.25))
    pole = (pole-axis*pole.dot(axis)).normalized()
    along = (.265**2-.241**2+length**2)/(2*length)
    elbow = shoulder + axis*along + pole*math.sqrt(max(0,.265**2-along**2))
    aim_bone(upper,elbow-shoulder)
    aim_bone(fore,upper.rotation_euler.to_matrix().inverted() @ (shoulder+axis*length-elbow))
    hand.rotation_euler = (-.15+.55*point,.03,.22 if side=="L" else -.22)
    for i in range(4):
        amount = curl if i or side=="L" else curl*(1-point)
        chain[f"Finger {i}.{side}"].rotation_euler.x = -amount


def pose(chain, time, location=(0,0,0), yaw=0, gesture="Rest", intensity=1,
         pace=0, gaze=0, down=0, targets=None):
    root, pelvis, spine, head = (chain[name] for name in ("Root","Pelvis","Spine","Head"))
    root.location = location
    root.rotation_euler.z = yaw
    phase = time*math.tau*1.62
    stride = math.sin(phase)
    pelvis.location.z = .92 + .014*abs(pace)*(-.44+abs(stride))
    pelvis.rotation_euler = (0,.018*pace*stride,.05*pace*math.cos(phase))
    left,right,lean,look = GESTURES[gesture]
    spine.rotation_euler = (lean*intensity-.026*pace,.024*pace*stride,-.06*pace*math.cos(phase))
    head.rotation_euler = ((look-lean*.5)*intensity+down+.016*math.sin(time*3),
                           -.031*math.sin(time*2),gaze)
    for s in (-1,1):
        chain["Brow "+str(s)].location.z = .069 + (.004+s*.001)*intensity*(gesture=="React in disbelief")
    for index,side in enumerate(("L","R")):
        s = index*2-1
        swing = s*math.sin(phase)
        lift = max(0,s*math.cos(phase))
        chain["Thigh."+side].rotation_euler = (pace*(.29*swing+.11*lift),s*.018,0)
        bend = -.48*abs(pace)*lift
        chain["Shin."+side].rotation_euler.x = bend
        chain["Ankle."+side].rotation_euler.x = -.7*(pace*(.29*swing+.11*lift)+bend)
        target = Vector(GESTURES["Rest"][index]).lerp(Vector((left,right)[index]),intensity)
        target.y += .13*pace*swing*(1-intensity*.55)
        if targets is not None and targets[index] is not None:
            target = Vector(targets[index])
        point = intensity if gesture in ("Point at car","Inspect interior") else 0
        reach(chain,side,target,.30+.52*point,point)


def record_actions():
    scene = bpy.context.scene
    scene.render.fps = 30
    chain = controls(bpy.data.collections[COLLECTION])
    root = chain["Root"]
    # Keep each reusable clip as a separate multi-object Blender action set with NLA strips.
    for gesture in (*GESTURES,"Walk in"):
        if gesture == "Rest":
            continue
        animated = [obj for name,obj in chain.items() if not name.startswith("Finger")]
        for obj in animated:
            obj.animation_data_create()
            obj.animation_data.action = None
        for frame in range(1,41,3):
            t = (frame-1)/30
            walking = gesture in ("Walk in","Step back")
            pace = 1 if gesture=="Walk in" else -.58 if gesture=="Step back" else 0
            travel = -.82*t if gesture=="Walk in" else .40*t if walking else 0
            turn = .56*ease(t) if gesture=="Turn to camera" else 0
            pose(chain,t,(0,travel,0),gesture=gesture if gesture in GESTURES else "Rest",
                 intensity=ease(t*2),pace=pace,gaze=turn,yaw=turn*.45)
            for obj in animated:
                obj.keyframe_insert("rotation_euler",frame=frame)
                obj.keyframe_insert("location",frame=frame)
        for obj in animated:
            data = obj.animation_data
            action = data.action
            action.name = f"YUB {gesture} | {obj.name.removeprefix('YUB | ')}"
            action.use_fake_user = True
            track = data.nla_tracks.new()
            track.name = gesture
            data.action = None
            track.strips.new(gesture,1,action)
            track.mute = True
    pose(chain,0,intensity=0)
    root["Animation"] = "Unmute one matching NLA track on all controls, or use motion.pose()."
