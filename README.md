# Forked stake

An adjustable forked branch for Blender, cut to a point at one end: for holding up poles, spits and lines.

![Four stakes made from the same model](images/shapes.jpg)

- **A real branch:** crooked, bumpy, with bark, bare patches and the stubs of cut twigs
- **Cut with an axe:** a sharpened point in long flat faces, and slanting tips
- **Any size:** from a small prop to a tall post
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Forked stake.blend`, or append the **Forked stake** object to your scene. Select it and change the settings in its Geometry Nodes modifier.
2. **For a common size,** use the settings under [Common sizes](#common-sizes).
3. Replace the three placeholder materials. The pictures here show [Oak bark](https://github.com/StoryUniverseStudio/bark-oak), with **Oak** and **Oak end grain** from [Oak wood](https://github.com/StoryUniverseStudio/wood-oak).

The origin is at ground level, so the point is already below ground.

Made and tested in Blender 5.3. Older versions haven't been tested.

## Settings

| Setting | What it does |
|---|---|
| Length | From the point to the bottom of the fork |
| Above ground | From the origin to the bottom of the fork |
| Thickness, Point | The size, and how much is sharpened |
| Fork angle, Prongs, Lean | The shape of the fork |
| Seed | A different stake for each number |
| Crookedness, Unevenness | How straight and how round it is |
| Knots | Stubs where twigs were cut off |
| Bark missing | Bare patches |
| Bark picture | The width of your bark texture |
| Bark, Wood, End grain | The materials |
| Detail | Hero, Standard or Background |

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "forked-stake-950-a:Hero"
```

| Piece | Height | For |
|---|---|---|
| Forked stake 950 A and B | Fork 65 cm up | Holding a pole over a fire |
| Short stake 600 | Fork 35 cm up | A spit, close to the coals |
| Tall stake 1700 | Fork 1.3 m up | A shelter or a drying line |

Names, sizes and origins match at every level, so you can swap one level for another.

## Detail levels

![Hero, Standard and Background versions](images/detail-levels.jpg)

| Level | Faces on Forked stake 950 A |
||---|---|
| Hero | 89,940 |
| Standard | 578 |
| Background | 94 |

![Close-up at Hero detail](images/close-up.jpg)

## Using your own materials

- Three point attributes, from 0 to 1, are there for your materials to use: `grime`, `wear` and `cavity`.
- The UV map is called `UVMap`. One unit is 1 metre.

The bark is scaled so that one picture wraps once round the stake, which suits a young branch.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None are included. The pictures use other repositories, made from the textures below with their colours adjusted.

All textures were made by [ambientCG](https://ambientcg.com/) and released under CC0. No credit is required, but they deserve it.

| Used for | Texture | Original | Also listed at | Download used |
|---|---|---|---|---|
| Bark | Bark 012 | [ambientCG](https://ambientcg.com/a/Bark012) | [CC0 Textures](https://cc0-textures.com/t/cc0t-bark-012) | [8K JPG](https://ambientcg.com/get?file=Bark012_8K-JPG.zip) |
| Point | Wood 049 | [ambientCG](https://ambientcg.com/a/Wood049) | [CC0 Textures](https://cc0-textures.com/t/cc0t-wood-049) | [8K JPG](https://ambientcg.com/get?file=Wood049_8K-JPG.zip) |
| Tips | Tree End 003 | [ambientCG](https://ambientcg.com/a/TreeEnd003) | [CC0 Textures](https://cc0-textures.com/t/cc0t-tree-end-003) | [4K JPG](https://ambientcg.com/get?file=TreeEnd003_4K-JPG.zip) |

See [ambientCG's licence page](https://docs.ambientcg.com/license/) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, chose the textures, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are ambientCG's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.1.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.0.1:** adds tags and a thumbnail to asset.json. The Blender files are the same
- **1.0.0:** first version
