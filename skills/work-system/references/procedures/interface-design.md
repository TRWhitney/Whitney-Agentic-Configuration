# Interface Design Procedure

Create or apply a recognizable visual style. Follow the agreed requirements, existing visual
style, and task scope.

## Ground the direction

Inspect the consumer's primary task, the interface's single job, real content, established
design system and components, prior designs, and any accepted prototype. Identify the subject,
audience, technical constraints, and the qualities the product should express. Build from the
subject's own materials, tools, terminology, and relationships rather than generic model
defaults. Use real subject matter throughout; placeholder content hides whether the design
actually fits.

Treat an established visual language and accepted prototype as primary sources unless the
accepted work changes them. New work should belong to the product rather than look distinctive
only in isolation. Keep agreed choices even when they resemble a common pattern.

If product meaning, the consumer's task, or a visual choice that changes the product or main
interaction is unsettled, do not invent it. Identify the missing decision and its effect. When
accepted intent leaves a minor visual choice open, use your judgment. Make one bold visual
choice justified by the subject and keep the rest of the design restrained.

## Plan a specific design

Choose a clear design direction. Lead the main view with the content, interaction, image, or
demonstration most characteristic of the subject. Use a centered headline, large metric,
supporting statistics, and gradient accent only when that structure fits the subject.

Choose each part of the design deliberately:

- **Hierarchy:** Assign one primary focal element and at most one primary action per view or
  section. Give secondary, tertiary, and destructive actions clearly lower visual weight instead
  of competing headers or equal-emphasis controls. Keep the main surface focused on the current
  task and move secondary metadata, bulk controls, and infrequent settings into menus, drawers, or
  disclosures rather than crowding the screen with badges, helper text, and toolbars.
- **Typography:** Choose two or more type roles that express the design direction. Define their
  relationship, scale, weight, width, spacing, and hierarchy. Give display text character
  without excess; keep body and utility text easy to read. Follow an established type system
  when one exists rather than changing it merely to appear novel.
- **Color and atmosphere:** Use a dominant palette with accents. Draw backgrounds, texture,
  depth, imagery, and contrast from the subject. Avoid spreading emphasis across many unrelated
  colors or adding effects that convey neither meaning nor atmosphere.
- **Composition:** Structure must communicate content relationships. Structural devices such as
  numbering, dividers, labels, and containers must encode real meaning. Numbering implies
  sequence and belongs only when content actually has that order. Each card must represent a
  genuine group rather than serve as the default container. Use asymmetry, overlap, density, or
  negative space when the design direction supports them, not as automatic signs of creativity.
  Use one spacing scale where spacing within a group is tighter than spacing between groups so
  proximity establishes grouping before borders do. Avoid nesting cards inside cards or stacking
  bordered panels with redundant headers; prefer whitespace, alignment, and subtle dividers unless
  a container marks a real semantic or interactive boundary. Define region sizing and scroll
  ownership explicitly: which regions stay fixed, which flex, which regions scroll independently
  without nested double scrollbars, and how columns collapse on narrow viewports. Cap prose line length for readability,
  align baselines and icon-label pairs optically, and use tabular numerals for aligned numbers,
  counters, and tables.
- **Motion:** Motion must serve the subject, hierarchy, or interaction. Prefer one coordinated
  sequence over scattered animations. Use restraint when extra motion would distract from the
  subject or interaction. Respect reduced-motion settings and never rely on animation alone to
  communicate meaning.
- **Complexity:** Match complexity to the direction. Expressive work may justify layered
  composition and rich motion. Minimal work demands precision in spacing, typography, alignment,
  and detail.

Watch for overused model defaults, including recent ones. Common outputs include a warm cream
field with a high-contrast serif and terracotta accent, a near-black field with one acid accent,
and a broadsheet layout with hairline rules and dense columns. Default sans faces, purple
gradients, uniformly rounded cards, and centered compositions are other familiar defaults. These
directions are legitimate when the subject calls for them; they are failures when selected
because the model reaches them for unrelated products. Do not replace one overused default with
another or repeat a signature from previous work without subject-specific cause.

Before building the interface or any prototypes for it, write and critique a compact design plan
containing:

- four to six named colors with exact values or accepted token references;
- two or more type roles with their scale and relationship;
- the primary focal element, the primary action when the view has one, and what is demoted or
  placed behind disclosure;
- a layout concept expressed in concise prose and, when useful, small ASCII wireframes;
- region sizing (fixed, fluid, scrolling), spacing rhythm, and breakpoint collapse behavior;
- a motion approach and the states it affects;
- one distinctive visual element.

Then critique the plan against the accepted sources. Replace any choice that could belong
unchanged to an unrelated product. Resolve contradictions between the design direction and
individual choices before changing production code. Present designs with enough detail to
compare. When trying the design is needed to decide, use the related prototype procedure if the
navigator exposes it; otherwise report the unresolved design decision.

## Build and critique

Follow the agreed design during implementation. Use the plan's tokens and relationships to
choose components. Reuse suitable components and tokens, but refactor or extend them when
forcing the design through an unsuitable abstraction would erase the accepted direction.

Use the same visual style across dark and light themes. Use adaptive units and account for
display sizes, real content variation, wrapping, overflow, loading, empty, error, disabled, and
intermediate states. Update the interface when data changes. Make controls legible and their
actions obvious. Keep controls usable by keyboard, focus visible, and motion reduced when
requested. Meet applicable accessibility requirements.

Prevent recurring layout failures in code: guard flex and grid children against clipping and
overflow (such as setting `min-w-0` or `min-h-0` where needed), prevent unintended horizontal
page scrolling on narrow viewports, avoid nested double scrollbars, and keep sticky or fixed
headers from covering content or focus rings. Preserve layout stability across state changes so
controls do not jump when validation messages, loading indicators, empty states, or counts appear
or clear, and keep interactive hit targets comfortably usable without colliding when labels wrap.

Write interface text from the consumer's perspective, using specific plain language and active
voice. Name an action the same way through the interaction. Errors explain what happened and how
to recover; empty states direct the next useful action. Match tone to the product, use sentence
case, and remove filler. Each element does one job. Avoid em dashes, sales pitch language,
implementation terminology, design rationale, and feature inventories in consumer-facing prose.

Render and inspect the interface throughout the build across relevant interactions, themes,
sizes, and states. For each relevant state, inspect both its appearance and an available
structural representation for hierarchy, semantics, alignment, clipping, contrast, focus, and
reflow. Read the related content, labels, values, and actions together in each relevant state.
Headings alone, file keys, lengths, and total element counts do not show these relationships.
Continue reading if a snippet
cuts them off. Watch for style
precedence that causes rules to cancel or override one another. Compare the result with the
accepted design direction, remove one unnecessary element, and refine the details that define
the design.

Where DOM or layout inspection is available, verify computed geometry alongside rendered images:
confirm zero unintended horizontal overflow (`scrollWidth <= clientWidth` on the document and
non-scrollable containers), unclipped text and controls, shared-axis alignment across sibling rows
and columns, and readable contrast in both light and dark themes. Stress-test boundary content
rather than one clean dataset: long unbroken names or titles, empty versus single versus many
items, multi-line wrapping in headers, tabs, and buttons, and both narrow mobile and wide desktop
viewports. Scan each rendered view for hierarchy: confirm that the primary content and any primary
action stand out before borders, badges, or secondary controls, and simplify competing emphasis or
redundant boxes.

This inspection guides iteration but does not replace final validation. Do not let refinement
change accepted behavior, expand scope, or conceal a missing product decision.

## Result

Include the accepted or applied direction, its existing constraints and sources, the compact
design plan, the visual and writing choices that constrain later work, affected views and
components, and any unresolved design decision. Identify the layout and breakpoint rules,
boundary-content states, and rendered states that later work must verify.
