# Interface Implementation Procedure

Apply an agreed visual direction and interface design during implementation. Follow the accepted
requirements, design plan, existing visual style, and task scope. If product meaning, the
consumer's task, or a visual choice that changes the product or main interaction is unsettled,
do not invent it; report the unresolved design decision.

## Build and critique

Follow the agreed design during implementation. Use the plan's tokens and relationships to
choose components. Reuse suitable components and tokens, but refactor or extend them when
forcing the design through an unsuitable abstraction would erase the accepted direction. When
accepted intent leaves a minor visual choice open, use your judgment with restraint.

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
Continue reading if a snippet cuts them off. Watch for style precedence that causes rules to
cancel or override one another. Compare the result with the accepted design direction, remove
one unnecessary element, and refine the details that define the design.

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

Include the applied visual direction, tokens and components changed, interface writing choices,
affected views, layout and breakpoint rules, boundary-content states, and rendered states that
validation must verify, plus any unresolved design decision.
