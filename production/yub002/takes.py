"""Run from repo root via python -m production.yub002.takes. Default is offline."""
from pathlib import Path
import argparse, time, wave
from tools.gemini_tts import Turn, request_body, generate

script = """This car could run on perfume. Listen to that. In nineteen sixty-three, Chrysler put a gas turbine under the bonnet. It could even run on peanut oil. At around eleven miles per gallon, though, imagine the perfume bill. Chrysler built fifty-five. Only nine survived."""
base = """Mature British automotive journalist speaking to one friend in a garage. Start immediately, read only the script verbatim in one flowing take around twenty seconds. Keep breaths short, no dramatic pauses, music or effects. Let the last sentence land quietly. """
directions = [
    "Sound genuinely curious. Let a little smile creep in on perfume bill.",
    "Dry, conversational road tester. Emphasise peanut, then underplay the joke.",
    "Warm and animated, with a slight lift on Listen to that. Sound wistful at the end."
]
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--confirmed-free-tier',action='store_true')
    live = parser.parse_args().confirmed_free_tier
    for i, direction in enumerate(directions,1):
        body = request_body([Turn(script)],model='gemini-3.8-flash-tts',voice='Orus',style=base+direction)
        assert body['input'][0]['content'][0]['text']==script
        if not live:
            print('Offline request validated', i, len(script.split()), 'words')
            continue
        path = Path('out/orus') / f'take-{i}.wav'
        path.parent.mkdir(parents=True,exist_ok=True)
        if i>1: time.sleep(25)
        generate(body,path)
        with wave.open(str(path)) as wav:
            print(i, wav.getnframes()/wav.getframerate(), 'seconds')
if __name__=='__main__': main()
