#!/usr/bin/env python3
import argparse
import json
import random
import shutil
import time
import urllib.request
from pathlib import Path


BASE_PROMPT = (
    "bk_bini_teen, 17 year old Korean high school boy, fragile teenager, "
    "slightly undernourished body, messy black hair, large sad dark eyes, "
    "soft pale skin, subtle eye bags, thin face, lonely expression, wearing "
    "black Korean school uniform, white shirt, dark tie, slim body, medical "
    "leg braces visible on both legs, cinematic realistic anime, solo character, "
    "character consistency, masterpiece, best quality"
)

NEGATIVE_PROMPT = (
    "low quality, blurry, bad anatomy, extra limbs, extra fingers, deformed hands, "
    "muscular body, adult man, old man, female, child, chibi, multiple people, "
    "duplicate character, cropped body, missing leg braces, wheelchair, text, "
    "watermark, logo"
)

CRUTCH_PROMPT_ADDITION = (
    "using a pair of forearm crutches, medical forearm crutches, both leg braces "
    "visible, careful posture"
)

ONE_CRUTCH_PROMPT_ADDITION = (
    "using one forearm crutch, medical forearm crutch, both leg braces visible, "
    "careful posture"
)

CRUTCH_NEGATIVE_ADDITION = (
    "armpit crutches, wheelchair, cane, walking stick, weapon, robotic arms, "
    "extra arms, extra hands"
)

LEG_BRACES_ONLY_NEGATIVE_ADDITION = (
    "forearm crutches, armpit crutches, wheelchair, cane, walking stick, weapon, "
    "robotic arms, extra arms, extra hands"
)

PROMPTS = [
    "full body front view, standing naturally, neutral expression, white background, character sheet",
    "full body back view, standing naturally, white background, character sheet",
    "full body left side view, character sheet",
    "full body right side view, character sheet",
    "full body 3/4 front left view, character sheet",
    "full body 3/4 front right view, character sheet",
    "standing, both medical leg braces clearly visible, full body",
    "lower body focus, medical leg braces clearly visible, black school trousers",
    "walking slowly in school hallway, full body",
    "walking outside school, full body",
    "standing at bus stop, full body",
    "looking down at his leg braces, full body",
    "sitting at classroom desk, leg braces visible",
    "studying alone in classroom, leg braces visible",
    "looking out classroom window, seated, leg braces visible",
    "holding notebook quietly, full body",
    "empty classroom after school, standing alone, full body",
    "standing beside classroom desk, full body",
    "walking through school corridor, full body",
    "standing alone in hallway, full body",
    "looking at classroom door, full body",
    "waiting quietly near stairs, full body",
    "evening hallway lighting, full body",
    "school corridor at sunset, full body",
    "slowly climbing stairs, holding rail, leg braces visible",
    "descending stairs carefully, holding rail, leg braces visible",
    "resting on stair landing, exhausted, leg braces visible",
    "holding stair rail, full body",
    "looking exhausted while climbing stairs, leg braces visible",
    "reaching top of staircase, full body",
    "forced smile, full body",
    "holding back tears, full body",
    "sad expression, full body",
    "lonely expression, full body",
    "hopeful expression, full body",
    "determined expression, full body",
    "angry but restrained, full body",
    "emotionally exhausted, full body",
    "walking home at night, full body",
    "streetlight illumination, full body",
    "rainy night, full body",
    "standing under rain, full body",
    "night convenience store, full body",
    "crossing empty street, full body",
    "sitting on bed, leg braces visible",
    "looking into mirror, full body",
    "forced smile in mirror, leg braces visible",
    "studying late at night, seated, leg braces visible",
    "looking at old photograph, seated",
    "standing alone in dark bedroom, full body",
]

# 15/50 images = 30% crutch-assisted. The user-specified indices are kept
# exactly, with seven additional mobility scenes added to satisfy the ratio.
CRUTCH_PROMPTS = {
    9: "walking slowly in school hallway with forearm crutches",
    10: "walking outside school with forearm crutches",
    11: "standing at bus stop with forearm crutches",
    12: "looking down at his leg braces while using forearm crutches, full body",
    19: "walking through school corridor with forearm crutches",
    20: "standing alone in hallway with forearm crutches",
    22: "waiting quietly near stairs with forearm crutches",
    23: "evening hallway lighting with forearm crutches, full body",
    25: "slowly climbing stairs, holding rail, one forearm crutch",
    26: "descending stairs carefully, holding rail, one forearm crutch, leg braces visible",
    27: "resting on stair landing with forearm crutches, exhausted, leg braces visible",
    29: "looking exhausted while climbing stairs, holding rail, one forearm crutch, leg braces visible",
    39: "walking home at night with forearm crutches",
    41: "rainy night with forearm crutches",
    44: "crossing empty street with forearm crutches",
}


def request_json(url, payload=None, timeout=30):
    if payload is None:
        return json.loads(urllib.request.urlopen(url, timeout=timeout).read())
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())


def wait_for_comfy(base_url):
    for _ in range(120):
        try:
            request_json(f"{base_url}/system_stats", timeout=5)
            return
        except Exception:
            time.sleep(2)
    raise RuntimeError("ComfyUI did not become ready")


def wait_for_output(base_url, prompt_id):
    for _ in range(360):
        time.sleep(2)
        history = request_json(f"{base_url}/history/{prompt_id}", timeout=10)
        if prompt_id not in history:
            continue
        item = history[prompt_id]
        if item.get("status", {}).get("status_str") == "error":
            raise RuntimeError(json.dumps(item.get("status"), indent=2))
        files = []
        for output in item.get("outputs", {}).values():
            for image in output.get("images", []):
                files.append(image["filename"])
        if files:
            return files
    raise TimeoutError(f"Timed out waiting for {prompt_id}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--comfy-url", default="http://127.0.0.1:8188")
    parser.add_argument("--workflow", default="/workspace/flux-lora/ComfyUI/workflows/bini_dark_korean_webtoon_test.json")
    parser.add_argument("--output-dir", default="/workspace/kingdom_underfoot/datasets/characters/bk_bini_body_lora/images")
    parser.add_argument("--comfy-output", default="/workspace/flux-lora/ComfyUI/output")
    parser.add_argument("--lora-name", default="bk_bini_teen/bini_flux_lora_v1.safetensors")
    parser.add_argument("--lora-strength", type=float, default=0.78)
    parser.add_argument("--width", type=int, default=1024)
    parser.add_argument("--height", type=int, default=1536)
    parser.add_argument("--steps", type=int, default=30)
    parser.add_argument("--start-index", type=int, default=1)
    parser.add_argument("--stop-index", type=int, default=50)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    workflow_path = Path(args.workflow)
    output_dir = Path(args.output_dir)
    comfy_output = Path(args.comfy_output)
    output_dir.mkdir(parents=True, exist_ok=True)

    wait_for_comfy(args.comfy_url)
    base_workflow = json.loads(workflow_path.read_text())

    manifest = []
    for index, scene in enumerate(PROMPTS, 1):
        if index < args.start_index or index > args.stop_index:
            continue

        png_path = output_dir / f"bini_body_{index:03d}.png"
        txt_path = output_dir / f"bini_body_{index:03d}.txt"
        uses_crutches = index in CRUTCH_PROMPTS
        scene_prompt = CRUTCH_PROMPTS.get(index, scene)
        if uses_crutches:
            crutch_addition = ONE_CRUTCH_PROMPT_ADDITION if "one forearm crutch" in scene_prompt else CRUTCH_PROMPT_ADDITION
            final_prompt = f"{BASE_PROMPT}, {scene_prompt}, {crutch_addition}"
            negative_prompt = f"{NEGATIVE_PROMPT}, {CRUTCH_NEGATIVE_ADDITION}"
        else:
            final_prompt = f"{BASE_PROMPT}, {scene_prompt}"
            negative_prompt = f"{NEGATIVE_PROMPT}, {LEG_BRACES_ONLY_NEGATIVE_ADDITION}"

        if png_path.exists() and txt_path.exists() and not args.overwrite:
            print(f"SKIP {index:03d} existing {png_path}", flush=True)
            manifest.append(
                {
                    "index": index,
                    "prompt": final_prompt,
                    "negative": negative_prompt,
                    "mobility": "leg_braces_and_forearm_crutches" if uses_crutches else "leg_braces_only",
                    "file": str(png_path),
                }
            )
            continue

        workflow = json.loads(json.dumps(base_workflow))
        workflow["4"]["inputs"]["text"] = final_prompt
        workflow["5"]["inputs"]["text"] = negative_prompt
        workflow["6"]["inputs"]["width"] = args.width
        workflow["6"]["inputs"]["height"] = args.height
        workflow["7"]["inputs"]["noise_seed"] = random.randint(1, 2**63 - 1)
        workflow["10"]["inputs"]["steps"] = args.steps
        workflow["13"]["inputs"]["filename_prefix"] = f"bini_body_gen_{index:03d}"
        workflow["14"]["inputs"]["lora_name"] = args.lora_name
        workflow["14"]["inputs"]["strength_model"] = args.lora_strength

        print(f"GENERATE {index:03d}: {scene_prompt}", flush=True)
        response = request_json(f"{args.comfy_url}/prompt", {"prompt": workflow})
        prompt_id = response["prompt_id"]
        generated = wait_for_output(args.comfy_url, prompt_id)
        src = comfy_output / generated[0]

        shutil.copy2(src, png_path)
        txt_path.write_text(final_prompt + "\n", encoding="utf-8")

        item = {
            "index": index,
            "prompt": final_prompt,
            "negative": negative_prompt,
            "mobility": "leg_braces_and_forearm_crutches" if uses_crutches else "leg_braces_only",
            "file": str(png_path),
            "source": str(src),
        }
        manifest.append(item)
        (output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        print(f"SAVED {png_path}", flush=True)

    (output_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"DONE {len(manifest)} files in {output_dir}", flush=True)


if __name__ == "__main__":
    main()
