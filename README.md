# Party of One · ComfyUI workflows

[Download the workflow kit](https://github.com/ptynow/cumfyui-workflows/archive/refs/heads/main.zip) · [Open the Telegram Mini App](https://t.me/PartyOfOneStudioBot?startapp)

![Fictional players in all 18 scenes](examples/costumes-18.jpg)

Choose a character in one of three sets. Each set has 18 editable ComfyUI graphs with built-in nodes. The people in the examples are fictional. Model weights are installed separately.

| Start with | First file | Recipe |
| --- | --- | --- |
| A selfie and a companion | [workflows/zhongli.json](workflows/zhongli.json) | Qwen Image Edit 2511, four Lightning steps per pass |
| A description | [text-to-image/zhongli.json](text-to-image/zhongli.json) | Animagine XL 4.0, single character |
| A selfie and the companion LoRA | [klein/zhongli.json](klein/zhongli.json) | FLUX.2 Klein 4B, [separate adapter required](klein/README.md) |

[Scenes](examples/costumes-18.jpg) · [Portraits from text](examples/xl-tags-18.jpg). Each sheet follows the game and character order in the table below.

The [original 4090 benchmark](https://github.com/ptynow/cumfyui-workflows/tree/46fbb034f6e00703481a0d312b58c0fd0168ccde/workflows) includes [Zhongli](examples/zhongli.png), [Acheron](examples/acheron.png) and [Von Lycaon](examples/von-lycaon.png). The example pictures and [hardware settings](examples/hardware.json) come from that version. The current selfie workflows use revised face instructions and a shared **Details to keep** field. Expect different drawings.

| Game | Companions |
| --- | --- |
| Genshin Impact | Yoimiya, Zhongli, Venti, Raiden Shogun, Furina, Neuvillette |
| Honkai Star Rail | March 7th, Kafka, Dan Heng, Firefly, Acheron, Aventurine |
| Zenless Zone Zero | Nicole Demara, Anby Demara, Billy Kid, Hoshimi Miyabi, Zhu Yuan, Von Lycaon |

## Put yourself in the scene

1. Extract the ZIP. Copy the contents of `input/` into `ComfyUI/input/`. The sample portraits let you check everything before using a photo of your own.
2. Install the files for `workflows/zhongli.json` using the helper below. The 18 scenes share about 31.02 GB of public weights on disk. They use [Qwen Image Edit 2511](https://huggingface.co/Qwen/Qwen-Image-Edit-2511) and the [four-step Lightning adapter](https://huggingface.co/lightx2v/Qwen-Image-Edit-2511-Lightning).
3. Drag `workflows/zhongli.json` into ComfyUI. Queue one render. The player should have a green Liyue mantle and Zhongli should have a brown coat. The portrait is saved under `output/PartyOfOne/Study/`.
4. Replace **Your selfie** with a clear, square photo. Leave **Zhongli guide** in place. Use a trusted server or your own computer. A remote server can keep uploads and job history.
5. The first sampler draws the player in a game-specific outfit. The second sees that drawing and the companion guide. The scene prompt repeats the outfit on the player’s side, which helps keep the two friends distinct. The base workflows contain no description of a fictional participant’s face.
6. Leave **Details to keep** blank for the first try. To emphasize a feature, use the teal text field below the selfie. Both passes use the same sentence. For example, try “The player has a short dark moustache, a clean-shaven chin and fine lines under both eyes.” The title tells you which side the player occupies. Leave the `[PLAYER DETAILS]` marker in the two prompt templates. These files use standard ComfyUI nodes. The Telegram app also checks visible details automatically on its own worker.
7. To change the pose, edit the action in the top box of **Scene directions** and change the seed on the second **4 steps** sampler. Keep the first seed fixed to reuse the player design. Skin color under different lighting, fine lines, facial hair, accessories and hands can still vary.

## Running Edit 2511 on a 24 GB GPU

Switching from Klein to Edit 2511 on our first RTX 4090 run exhausted GPU memory while loading the model. Restarting ComfyUI with more reserved memory and a different allocator got the four-step workflow running at 1024 × 1024. These are the settings from our Linux test using PyTorch 2.8.0 and CUDA 12.8. They can slow down rendering by moving some of the model to system RAM.

If you hit this issue on a similar system, stop your own ComfyUI process first. From the ComfyUI directory, in the environment you normally use to start it, run the following command. Remove any conflicting memory flags.

```sh
PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True python main.py \
  --reserve-vram 7 --disable-cuda-malloc --disable-dynamic-vram \
  --disable-fast-disk --disable-pinned-memory --cache-none
```

The [tested ComfyUI revision](https://github.com/Comfy-Org/ComfyUI/tree/96489a738aa2b10cf8505d63348543d5d9e0595a) supports those flags. Other installations can differ. Check `python main.py --help` before changing launch options. This command is for the image editor on a Linux NVIDIA machine. The text-only workflow has a much smaller model.

## Draw a portrait from words

Install the [Animagine XL 4.0](https://huggingface.co/cagliostrolab/animagine-xl-4.0) checkpoint for `text-to-image/zhongli.json`. It needs about 6.94 GB on disk and no image input. Drag the file into ComfyUI and run it. Edit **Describe your portrait** to change the character, pose, expression or location. The other text-only workflows use the same checkpoint. This recipe starts from noise, so a name and a few tags can still miss costume details.

## Get just the files you need

Run these commands from the extracted folder using Python 3.11 or newer. Replace `/path/to/ComfyUI` with your ComfyUI directory. Choose the desired JSON in all three commands. The first lists the files and sizes offline. The second downloads pinned Hugging Face files, and the third verifies the installed hashes. Refresh ComfyUI after installation.

```sh
python3 tools/models.py workflows/zhongli.json
python3 tools/models.py workflows/zhongli.json --comfy /path/to/ComfyUI --download
python3 tools/models.py workflows/zhongli.json --comfy /path/to/ComfyUI --verify
```

The file size on disk differs from the GPU memory needed. Check the checkpoint terms and any third-party rights before using the output. This is an independent fan study. Each row of [scenes.json](scenes.json) lists the guide filename, player side, seeds and hashes of the original benchmark results. The individual benchmark archives are separate from this repository.
