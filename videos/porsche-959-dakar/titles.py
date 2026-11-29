"""Generate the first-frame hook, Dakar results and optically safe burned-in captions."""

from pathlib import Path
import sys

HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Hook,Open Sans,84,&H00281912,&H000000FF,&H42E9F6FF,&H82E9F6FF,-1,0,0,0,100,100,0.7,0,1,1.5,0,8,95,135,275,1
Style: Chapter,Open Sans,49,&H008CE2FF,&H000000FF,&H6031281B,&H8231281B,-1,0,0,0,100,100,3,0,1,2,1,8,95,135,225,1
Style: Result,Open Sans,74,&H00E9F6FF,&H000000FF,&H60221309,&H82221309,-1,0,0,0,100,100,0.4,0,1,3,2,8,95,135,306,1
Style: Caption,Open Sans,46,&H00F6FAFF,&H000000FF,&H4D171511,&H75171511,-1,0,0,0,100,100,0,0,1,3.4,1.5,2,108,156,346,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def stamp(value):
    seconds, hundredths = divmod(round(value*100),100)
    minutes, seconds = divmod(seconds,60)
    return f"0:{minutes:02d}:{seconds:02d}.{hundredths:02d}"


def write(output):
    captions = [
        (0,3,"Hook",r"PORSCHE TOOK A\NSUPERCAR INTO\NTHE DESERT."),
        (3,7,"Chapter","1985"),
        (3.17,7,"Result","ZERO FINISHERS"),
        (7,12,"Chapter","1986"),
        (7.22,9.56,"Result","PORSCHE RETURNS"),
        (9.78,11.96,"Caption","This time, they didn’t just finish."),
        (12,17.85,"Chapter","1986  /  PARIS–DAKAR"),
        (12.10,12.68,"Result","1ST"),
        (12.68,13.48,"Result","1ST  /  2ND"),
        (13.48,17.85,"Result","1ST  /  2ND  /  6TH"),
        (15.58,17.05,"Caption","A twin-turbo Porsche"),
        (17.05,18.99,"Caption",r"beating the desert\Nis already ridiculous."),
        (19.21,21.31,"Caption","Doing it with a one-two finish"),
        (21.31,23,"Caption",r"is {\c&H8CE2FF&}just unfair."),
    ]
    output.write_text(HEADER+"".join(
        f"Dialogue: 0,{stamp(a)},{stamp(b)},{style},,0,0,0,,{caption}\n"
        for a,b,style,caption in captions
    ),encoding="utf-8")


if __name__ == "__main__":
    write(Path(sys.argv[1]))
