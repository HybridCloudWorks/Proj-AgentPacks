# Source Traceability

This pack had no user-supplied source files. Nothing was consolidated, and [SOURCE_HASHES.md](SOURCE_HASHES.md) has no entries.

## Where the pack came from

| Source | Disposition |
|---|---|
| This repository's AWS Expert Designer pack (`aws-expert-designer-pack`) | Model for the pack's structure: agent, contract instruction, five provider skills, eight prompts, examples, templates, tests and compatibility metadata. Its AWS content was replaced, not carried over. |
| This repository's Azure Expert Designer pack (`azure-expert-designer-pack`) | Second model for the same structure, and for a provider whose draw.io library has no boundary shapes, so that boundaries are plain labelled containers. |
| The repository's former Draw.io foundation (retired 2026-12-08; in Git history under `shared-primitives/`) | The five provider-neutral skills (`drawio-core-generation`, `drawio-xml-authoring`, `drawio-visual-quality-and-preservation`, `diagram-validation-and-evidence`, `drawio-render-export-and-review`) began as byte-identical copies of foundation 1.3.0 and are now owned and maintained in this pack. Their provider reference and icon catalog are the pack's source for every Google Cloud icon name and style. |

## External authoritative sources

| Source | Use |
|---|---|
| `https://cloud.google.com/icons` | The authoritative source of Google Cloud's icons: the current core product icons and product category icons, the legacy console icons download, and the product icon guide that assigns a product to its category. The shared provider reference records that the downloads were checked on 2026-11-01 (19 core product icons, 26 category icons, no Gemini icon) and that the download links were unchanged on 2026-12-08. |
| `https://cloud.google.com/vpc/docs/vpc` | Network scope: "VPC networks, including their associated routes and firewall rules, are global resources. Subnets are regional resources", as the shared provider reference quotes it. Why a VPC network frame sits in its project and never in a region, and a subnet frame sits in a region and never in a zone. |
| `https://cloud.google.com/vpc/docs/shared-vpc` | Shared VPC ownership: the host project owns the network, and service projects own their resources and attach them to the host project's subnets. Why a service project's resources are drawn in that project's frame and joined to the host project's subnet by a labelled edge. |
| `https://cloud.google.com/resource-manager/docs/cloud-platform-resource-hierarchy` | The resource hierarchy: organization, folders and projects. Why ownership nests organization > folder > project and a project frame is never drawn inside another project frame. |
| `https://github.com/jgraph/drawio` | The draw.io source and palettes. The "Google Cloud Platform" current library (`gcp3`, shapes `mxgraph.gcp3.*`) is the pack's approved icon mapping: the icon catalog in `diagram-validation-and-evidence` was built from draw.io 32.8.2 on 2026-12-08, and `check_drawio.py --find "<product>"` prints each style from it. The library is maintained by the draw.io project; it is a copy of Google's icons, not a Google-maintained library. |
| `https://github.com/Agents365-ai/drawio-skill` | Generic Draw.io generation, import, layout, repair, validation, and export foundation, reused through the pack's provider-neutral Draw.io skills. |

## Community source, not official and not vendored

| Source | Use and caveat |
|---|---|
| `https://github.com/VeslavG/google-cloud-new-icons-2025` | A community-maintained draw.io library of Google's 2025 icons. It was inspected on 2026-12-08 only as a cross-check of the icon set's size: 19 core product icons and 26 category icons. It is not an official source and is not maintained by Google. The repository carried no licence file when it was inspected, so none of its images or files are copied into this pack, and the pack does not depend on it. Google's icon page above remains the authority. |

## Editorial additions

The following are pack-level decisions, not statements taken from a source: the house boundary styles and their colours (the `gcp3` library has no boundary shapes); the house icon size of 48 px on the longer side in the palette's proportions; the location-only region frame for regional resources outside the VPC network; evidence labels and the source-versus-assumption split; the evidence matrix; deterministic package tests; and the hard distinction between structural and renderer-based visual verification. `DESIGN_DECISIONS.md` gives the reasons.

## Not verified here

The documentation of these files was written from the pack's own installed content and its provider-neutral references. The external pages above were not fetched again while these documents were written; the dates given are the dates the pack's references record. Recheck Google's icon page and product documentation before relying on a product name, a category or a scope fact that may have changed.
