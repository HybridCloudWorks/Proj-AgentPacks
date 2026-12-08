# Layout modes

A layout mode says how much one page shows and how it is annotated. It does not change the architecture, the provider's icons or the provider's colours.

## What each mode contains

| | COMPACT | STANDARD | DETAILED |
|---|---|---|---|
| Reader | Executives, stakeholders, a first overview | Architects and engineers; the default | Network, security, operations and implementation |
| Provider icons on a page | up to 12 | up to 25 | up to 40 |
| Shown | Main services and the boundaries that matter to the story | Every service in scope and every real boundary | Every service, boundary, subnet and control that carries a flow |
| Icon size | The provider's standard size, one size on the page | The same | The same |
| Smallest font | 12 | 10 | 10 |
| Edge labels | Only where the meaning is not obvious | Main flows; a protocol where the source states one | Every flow; protocol and port where the source states them |
| Legend | When two or more line styles are used | The same | Always. The static check reports only the two-style case |
| Communication matrix | No | On request | Required from eight flows |

Icons are the same size in every mode. A page that does not fit its mode is split into views or moved to the next mode with the user's agreement; it is not scaled down.

A provider skill may ask for more than a mode does. Where it requires a label on every edge, that holds in every mode, and COMPACT only keeps those labels short.

The pack's layout skill gives the spacing between slots, the padding inside boundaries and the page size for each mode. Whatever those values are, two icons are never closer than 20 px and no font is below 10.

## How the mode is chosen

`python scripts/check_visual.py --select-mode [FILE] [--requested MODE] [--audience TEXT]` prints the mode, its source and the reason. The sources, in order:

1. **requested**: the user named a mode. For an existing diagram of another mode the output says `changes_mode: true`: that is a re-layout the user must have asked for.
2. **recorded**: the file carries a `layoutMode` attribute.
3. **inferred**: from the densest page of the file. More than 25 icons, containers nested six deep, or four or more edges of which half carry a protocol or port give DETAILED. Ten icons or fewer, nesting of two or less and no protocol on any edge give COMPACT. Anything else is STANDARD.
4. **audience**: for a new diagram, words such as "executive", "overview" or "summary" give COMPACT; "network", "security engineer", "implementation" or "operations" give DETAILED. A description that names both gives STANDARD: ask which reader matters more.
5. **default**: STANDARD.

An existing diagram keeps its mode through every UPDATE, REPAIR and REFLOW. A check with `--baseline ORIGINAL` uses the original's mode, recorded or inferred, and says so when the edited file would be another mode on its own.

## Recording the mode

```xml
<object id="title" label="Orders platform" layoutMode="STANDARD">
  <mxCell style="text;html=1;fontSize=18;" vertex="1" parent="1">
    <mxGeometry x="40" y="20" width="400" height="30" as="geometry" />
  </mxCell>
</object>
```

The first `layoutMode` in the file is the one that counts. A value that is not COMPACT, STANDARD or DETAILED is reported and ignored.

## What a mode changes in the checks

| Rule | COMPACT | STANDARD | DETAILED |
|---|---|---|---|
| `V-DENSITY`: icons over the budget | over 12 | over 25 | over 40 |
| `V-MODE-FONT`: font from 10 to below 12 | warning | | |
| `V-FLOW-LABEL`: an attached edge without a label | | | warning |
| `V-MATRIX`: eight or more flows and no matrix named | | | warning |

Every other rule is the same in all three modes.
