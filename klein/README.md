# Companion adapter workflows

Use these 18 files with the Party of One **18 Companions** LoRA for FLUX.2 Klein 4B, step 600. The repository contains workflows and fictional example inputs only. You can run the [Qwen scenes](../workflows) without this adapter.

1. Copy the contents of [input](../input) to `ComfyUI/input/`.
2. Run `python3 tools/models.py klein/zhongli.json` from the repository root to list the three base files. Follow the [installation instructions](../README.md#get-just-the-files-you-need).
3. Save the separate step 600 LoRA in `ComfyUI/models/loras/cast-0600.safetensors`. Its SHA-256 is `0cc0d27e12709f2954b96a51b0527abed0ad0644681840d452fbc512855ccd41`.
4. Open [zhongli.json](zhongli.json). The first pass draws the fictional player. The second uses the guide and LoRA at **0.68**. Change only the first photo to use your own.
5. Each graph already has a trigger, guide and matching description. Keep these aligned when editing the scene. Watch for swapped clothing and missed accessories.

| Game | Character | Trigger |
| --- | --- | --- |
| Genshin Impact | Yoimiya | `pofyoimiya Yoimiya` |
| Genshin Impact | Zhongli | `pofzhongli Zhongli` |
| Genshin Impact | Venti | `pofventi Venti` |
| Genshin Impact | Raiden Shogun | `pofraidenshogun Raiden Shogun` |
| Genshin Impact | Furina | `poffurina Furina` |
| Genshin Impact | Neuvillette | `pofneuvillette Neuvillette` |
| Honkai: Star Rail | March 7th | `pofmarch7th March 7th` |
| Honkai: Star Rail | Kafka | `pofkafka Kafka` |
| Honkai: Star Rail | Dan Heng | `pofdanheng Dan Heng` |
| Honkai: Star Rail | Firefly | `poffirefly Firefly` |
| Honkai: Star Rail | Acheron | `pofacheron Acheron` |
| Honkai: Star Rail | Aventurine | `pofaventurine Aventurine` |
| Zenless Zone Zero | Nicole Demara | `pofnicoledemara Nicole Demara` |
| Zenless Zone Zero | Anby Demara | `pofanbydemara Anby Demara` |
| Zenless Zone Zero | Billy Kid | `pofbillykid Billy Kid` |
| Zenless Zone Zero | Hoshimi Miyabi | `pofhoshimimiyabi Hoshimi Miyabi` |
| Zenless Zone Zero | Zhu Yuan | `pofzhuyuan Zhu Yuan` |
| Zenless Zone Zero | Von Lycaon | `pofvonlycaon Von Lycaon` |
