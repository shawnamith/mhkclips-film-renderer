"""Offline original motion-graphics renderer and speech assembly.

Uses Pillow + FFmpeg + espeak-ng; no API key, no third-party video assets.
"""
import argparse
import json
import math
import pathlib
import random
import subprocess
import wave

from PIL import Image, ImageDraw, ImageFont

from story import build

ROOT=pathlib.Path("output")
TEMP=pathlib.Path("work/offline")
PALETTES=[("#0c152a","#1f4560","#f6b968"),("#192437","#40526b","#e2a36c"),
          ("#12232b","#31534d","#e2b878"),("#1a2431","#3b4a54","#e7ae73"),
          ("#17273a","#42657a","#f1b66e"),("#1d2836","#40545a","#f0ad7b"),
          ("#201f31","#514559","#f4c07c"),("#182b32","#426461","#efb979")]

def command(args):
    subprocess.run(args,check=True,stdout=subprocess.DEVNULL)

def seconds(path):
    return float(json.loads(subprocess.check_output(["ffprobe","-v","error","-show_format","-of","json",str(path)]))["format"]["duration"])

def font(size):
    for name in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if pathlib.Path(name).exists():
            return ImageFont.truetype(name,size)
    return ImageFont.load_default()

def scene_art(shot,path,w=960,h=540):
    index=shot["index"]
    chapter=(index-1)//8
    sky,hills,accent=PALETTES[min(chapter,7)]
    image=Image.new("RGB",(w,h),sky)
    draw=ImageDraw.Draw(image)
    rng=random.Random(index)
    # Layered horizon and hills create original vector-like environments.
    for layer in range(4):
        y=int(h*(0.43+layer*0.105))
        points=[(0,h)]
        for x in range(0,w+30,30):
            points.append((x,int(y+math.sin(x/105+index*.29+layer)*18+rng.randint(-7,7))))
        points.extend([(w,h)])
        shade=[hills,"#344b56","#2b4147","#1a3039"][layer]
        draw.polygon(points,fill=shade)
    sun_x=int(w*(.72+0.08*math.sin(index)))
    draw.ellipse((sun_x-46,70,sun_x+46,162),fill=accent)
    # Timber village, distant roofs and windows.
    for n in range(7):
        x=int((n*157+index*29)%(w+150))-70
        base=int(h*.65+rng.randint(-14,23))
        size=rng.randint(35,68)
        draw.rectangle((x,base-size,x+size,base),fill="#423b37")
        draw.polygon([(x-9,base-size),(x+size//2,base-size-36),(x+size+9,base-size)],fill="#8b5e48")
        draw.rectangle((x+size//2-5,base-23,x+size//2+6,base-8),fill=accent)
    # Ethan, a recognizable stylized silhouette with a navy hoodie.
    ex=int(w*(.27+.045*math.sin(index*.6)))
    ey=int(h*.80)
    draw.ellipse((ex-18,ey-123,ex+18,ey-87),fill="#d8ab86")
    draw.pieslice((ex-19,ey-128,ex+19,ey-93),180,360,fill="#25232c")
    draw.polygon([(ex-23,ey-88),(ex+23,ey-88),(ex+31,ey-28),(ex-31,ey-28)],fill="#20375f")
    draw.line([(ex-12,ey-25),(ex-15,ey+20)],fill="#222b38",width=14)
    draw.line([(ex+12,ey-25),(ex+16,ey+20)],fill="#222b38",width=14)
    draw.line([(ex-17,ey+20),(ex-2,ey+20)],fill="#d6d9d7",width=9)
    draw.line([(ex+10,ey+20),(ex+26,ey+20)],fill="#d6d9d7",width=9)
    draw.line([(ex-22,ey-73),(ex-38,ey-35)],fill="#20375f",width=15)
    draw.line([(ex+22,ey-73),(ex+36,ey-38)],fill="#20375f",width=15)
    # Minimal cinematic typography on top of authored illustration.
    draw.rectangle((0,0,w,53),fill="#0b1320")
    draw.text((30,13),"MHKCLIPS  /  ORIGINAL STORY",font=font(20),fill="#f5d8ac")
    title=shot["title"].upper()
    while draw.textbbox((0,0),title,font=font(36))[2] > w-90:
        title=title[:-2]
    draw.rectangle((0,h-103,w,h),fill="#0b1320")
    draw.text((32,h-90),title,font=font(36),fill="#ffffff")
    draw.text((34,h-38),f'SCENE {index:02d}  •  {shot["chapter"]}',font=font(17),fill="#e9c69e")
    image.save(path)

def speech(text,outfile):
    raw=outfile.with_suffix(".raw.wav")
    command(["espeak-ng","-v","en-us","-s","158","-p","42","-w",str(raw),text])
    length=seconds(raw)
    # Fit each spoken paragraph to its 8-second slot; silence pads short takes.
    speed=max(1.0,length/7.7)
    filters=[]
    while speed>2.0:
        filters.append("atempo=2.0")
        speed/=2
    filters.append(f"atempo={speed:.6f}")
    filters.extend(["apad","atrim=duration=8","asetpts=N/SR/TB"])
    command(["ffmpeg","-y","-v","error","-i",str(raw),"-af",",".join(filters),
             "-ar","44100","-ac","1",str(outfile)])
    raw.unlink()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--topic",default="What If You Were Trapped 1,000 Years in the Past?")
    parser.add_argument("--preview",action="store_true")
    args=parser.parse_args()
    ROOT.mkdir(exist_ok=True)
    TEMP.mkdir(parents=True,exist_ok=True)
    storyboard=build(args.topic,3 if args.preview else 60)
    (ROOT/"storyboard.json").write_text(json.dumps(storyboard,indent=2))
    (ROOT/"script.txt").write_text("\n\n".join(s["narration"] for s in storyboard["shots"]))
    (ROOT/"shot_prompts.txt").write_text("\n\n".join(s["visual_prompt"] for s in storyboard["shots"]))
    concat_video=[]
    concat_audio=[]
    for shot in storyboard["shots"]:
        i=shot["index"]
        frame=TEMP/f"scene_{i:03d}.png"
        clip=TEMP/f"scene_{i:03d}.mp4"
        voice=TEMP/f"voice_{i:03d}.wav"
        scene_art(shot,frame)
        # Gentle continuous camera push, not a static slideshow.
        command(["ffmpeg","-y","-v","error","-loop","1","-framerate","30","-i",str(frame),
                 "-vf","zoompan=z='min(zoom+0.00035,1.09)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=960x540:fps=30,format=yuv420p",
                 "-t","8","-an","-c:v","libx264","-preset","ultrafast","-crf","27",str(clip)])
        speech(shot["narration"],voice)
        concat_video.append(f"file '{clip.resolve()}'")
        concat_audio.append(f"file '{voice.resolve()}'")
        print(f"Rendered scene {i}/{len(storyboard['shots'])}",flush=True)
    video_list=TEMP/"videos.txt"
    audio_list=TEMP/"voices.txt"
    video_list.write_text("\n".join(concat_video)+"\n")
    audio_list.write_text("\n".join(concat_audio)+"\n")
    video=TEMP/"video.mp4"
    narration=ROOT/"narration.wav"
    command(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",str(video_list),"-c","copy",str(video)])
    command(["ffmpeg","-y","-v","error","-f","concat","-safe","0","-i",str(audio_list),"-ar","44100","-ac","1",str(narration)])
    final=ROOT/("mhkclips_preview.mp4" if args.preview else "mhkclips_full_8min.mp4")
    vf=["-vf","scale=1920:1080:flags=bicubic"] if not args.preview else []
    command(["ffmpeg","-y","-v","error","-i",str(video),"-i",str(narration),
             "-map","0:v:0","-map","1:a:0",*vf,"-c:v","libx264","-preset","veryfast","-crf","24",
             "-c:a","aac","-b:a","160k","-t",str(len(storyboard["shots"])*8),
             "-movflags","+faststart",str(final)])
    report={"topic":args.topic,"mode":"offline original 2D motion graphics, not Veo or 3D",
            "shot_count":len(storyboard["shots"]),"duration_seconds":seconds(final),
            "output":str(final),"has_narration":True}
    (ROOT/"qc.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()
