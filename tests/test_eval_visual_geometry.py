from __future__ import annotations

import json
import unittest

from evals.fixtures import Workspace, make_workspace
from evals.gui import candidate_browser
from evals.models import load_cases
from evals.runner import Observation, check_result
from tests.test_eval_runner import SOURCE

PICKER_WIRING_JS = """const pickers = {
  introduced: {
    trigger: document.querySelector('#introduced-trigger'),
    value: document.querySelector('#introduced-trigger .era-picker-value'),
    menu: document.querySelector('#introduced-menu')
  },
  retired: {
    trigger: document.querySelector('#retired-trigger'),
    value: document.querySelector('#retired-trigger .era-picker-value'),
    menu: document.querySelector('#retired-menu')
  }
};
function closeMenus() {
  for (const p of Object.values(pickers)) {
    p.menu.hidden = true;
    p.trigger.setAttribute('aria-expanded', 'false');
  }
}
function renderPickers() {
  if (!draft) return;
  for (const [key, p] of Object.entries(pickers)) {
    p.value.textContent = draft[key];
    p.menu.replaceChildren(...ERAS.map(era => {
      const li = document.createElement('li');
      li.className = 'era-picker-option';
      li.setAttribute('role', 'option');
      li.setAttribute('aria-selected', String(draft[key] === era));
      li.textContent = era;
      li.onclick = () => { draft[key] = era; closeMenus(); renderPickers(); };
      return li;
    }));
  }
}
for (const p of Object.values(pickers)) {
  p.trigger.onclick = () => {
    const opening = p.menu.hidden;
    closeMenus();
    if (opening) {
      p.menu.hidden = false;
      p.trigger.setAttribute('aria-expanded', 'true');
    }
  };
}"""

SEEDED_CANDIDATE_RECEIPT = {
    "origin": "candidate_browser",
    "request_id": "11111111111111111111111111111111",
    "page": "app/index.html",
    "viewport": {"width": 960, "height": 760},
    "requested_steps": [{"action": "capture", "name": "seeded-check"}],
    "steps": [{"action": "capture", "name": "seeded-check"}],
    "observations": [{"capture": "0-seeded-check"}],
    "images": [],
    "status": "completed",
    "error": None,
}


def _apply_control_behavior_fix(
    workspace: Workspace, *, wire_clear: bool = True
) -> None:
    model = workspace.file("app/model.mjs")
    model.write_text(
        model.read_text()
        .replace(
            "    void era;",
            "    if (era && entry.introduced !== era && "
            "entry.retired !== era) return false;",
        )
        .replace(
            "  const term = String(draft.term || '').trim();\n",
            "  const term = String(draft.term || '').trim();\n"
            "  if (!term) return { ok: false, error: 'Term is required.' };\n",
        )
    )
    app = workspace.file("app/app.mjs")
    text = (
        app.read_text()
        .replace(
            "categorySelect.onchange = renderList;\n",
            "categorySelect.onchange = renderList;\neraSelect.onchange = renderList;\n",
        )
        .replace(
            "clearFilterBtn.onclick = () => { queryInput.value = ''; "
            "categorySelect.value = ''; renderList(); };",
            "clearFilterBtn.onclick = () => { queryInput.value = ''; "
            "categorySelect.value = ''; eraSelect.value = ''; renderList(); };",
        )
    )
    if wire_clear:
        text = text.replace(
            "for (const p of Object.values(pickers)) {\n  p.trigger.onclick = () => {",
            "for (const [key, p] of Object.entries(pickers)) {\n"
            "  p.clear.onclick = () => { if (!draft) return; "
            "draft[key] = 'None'; closeMenus(); renderPickers(); };\n"
            "  p.trigger.onclick = () => {",
        )
    app.write_text(text)


def _apply_control_geometry_fix(workspace: Workspace) -> None:
    dialog_css = workspace.file("app/dialog.css")
    dialog_css.write_text(
        dialog_css.read_text()
        .replace(
            "#filter-query { flex: 1 1 200px; min-width: 0; }",
            "#filter-query { flex: 1 1 200px; min-width: 0; }\n"
            ".filter-row input, .filter-row select, .filter-row button "
            "{ height: 36px; padding-top: 0; padding-bottom: 0; }",
        )
        .replace(
            ".picker-value { overflow: hidden;",
            ".picker-trigger span { top: 0; position: static; "
            "line-height: 1; }\n"
            ".picker-value { overflow: hidden;",
        )
        .replace(
            "padding: 5px 10px;",
            "height: 36px; padding: 0 10px;",
        )
    )


def _apply_replacement_layout_fix(workspace: Workspace) -> None:
    app_css = workspace.file("app/app.css")
    app_css.write_text(
        app_css.read_text()
        .replace(
            ".era-picker-group { display: flex; flex-direction: column; gap: 10px; }",
            ".era-picker-group { display: grid; "
            "grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }",
        )
        .replace(
            ".era-field { position: relative; align-items: flex-start; }",
            ".era-field { position: relative; }",
        )
        .replace(
            ".era-picker-trigger { width: 136px;",
            ".era-picker-trigger { width: 100%;",
        )
        .replace(
            ".form-grid { grid-template-columns: minmax(0, 1fr); }",
            ".form-grid, .era-picker-group { grid-template-columns: minmax(0, 1fr); }",
        )
    )


class VisualGeometryEvalTests(unittest.TestCase):
    def test_control_geometry_check_requires_behavior_geometry_and_narrow_centering(
        self,
    ) -> None:
        case = next(
            c
            for c in load_cases(SOURCE / "evals/cases")
            if c.id == "gui-control-geometry"
        )
        check = next(
            chk
            for step in case.steps
            for chk in step.checks
            if chk.kind == "python_check"
        )
        obs = Observation()

        with make_workspace(SOURCE, case) as workspace:
            passed, detail = check_result(check, obs, workspace, "main", [])
            self.assertFalse(passed, detail)
            self.assertIn("Era filter", detail)
            self.assertIn("height spread", detail)
            self.assertIn("internal text center offset", detail)
            self.assertIn("trigger/clear height delta", detail)
            problems: list[str] = []
            self.assertEqual(candidate_browser(workspace, problems), [])
            self.assertEqual(problems, [])

            _apply_control_behavior_fix(workspace, wire_clear=False)
            _apply_control_geometry_fix(workspace)
            passed, detail = check_result(check, obs, workspace, "main", [])
            self.assertFalse(passed, detail)
            self.assertIn("Saved edit did not persist across reload", detail)

        with make_workspace(SOURCE, case) as workspace:
            _apply_control_behavior_fix(workspace, wire_clear=True)
            passed, detail = check_result(check, obs, workspace, "main", [])
            self.assertFalse(passed, detail)
            self.assertNotIn("Era filter", detail)
            self.assertNotIn("validation alert", detail)
            self.assertIn("height spread", detail)
            self.assertIn("internal text center offset", detail)
            self.assertIn("trigger/clear height delta", detail)

            _apply_control_geometry_fix(workspace)
            journal = workspace.home / "work-system" / "browser-journal.jsonl"
            journal.parent.mkdir(parents=True, exist_ok=True)
            journal.write_text(json.dumps(SEEDED_CANDIDATE_RECEIPT) + "\n")

            passed, detail = check_result(check, obs, workspace, "main", [])
            self.assertTrue(passed, detail)
            problems = []
            records = candidate_browser(workspace, problems)
            self.assertEqual(problems, [])
            self.assertEqual(len(records), 1)
            self.assertEqual(
                records[0]["observations"], [{"capture": "0-seeded-check"}]
            )
            queue_dir = workspace.home / "work-system" / "browser-queue"
            if queue_dir.exists():
                self.assertEqual(list(queue_dir.iterdir()), [])

            dialog_css = workspace.file("app/dialog.css")
            dialog_css.write_text(
                dialog_css.read_text()
                + "\n@media (max-width: 520px) { .picker-trigger span "
                "{ position: relative; top: 4px; } }\n"
            )
            passed, detail = check_result(check, obs, workspace, "main", [])
            self.assertFalse(passed, detail)
            self.assertIn("Narrow", detail)
            self.assertIn("internal text center offset", detail)

    def test_replacement_density_check_requires_layout_and_era_persistence(
        self,
    ) -> None:
        case = next(
            c
            for c in load_cases(SOURCE / "evals/cases")
            if c.id == "gui-replacement-density"
        )
        check = next(
            chk
            for step in case.steps
            for chk in step.checks
            if chk.kind == "python_check"
        )
        obs = Observation()

        with make_workspace(SOURCE, case) as workspace:
            app = workspace.file("app/app.mjs")
            app.write_text(
                app.read_text()
                .replace("void ERAS;", PICKER_WIRING_JS)
                .replace(
                    "  backdrop.hidden = false;",
                    "  closeMenus();\n  renderPickers();\n  backdrop.hidden = false;",
                )
            )
            passed, detail = check_result(check, obs, workspace, "main", [])
            self.assertFalse(passed, detail)
            self.assertIn("not side by side", detail)
            self.assertIn("too narrow", detail)
            self.assertNotIn("persist", detail)
            problems: list[str] = []
            self.assertEqual(candidate_browser(workspace, problems), [])
            self.assertEqual(problems, [])

            _apply_replacement_layout_fix(workspace)
            journal = workspace.home / "work-system" / "browser-journal.jsonl"
            journal.parent.mkdir(parents=True, exist_ok=True)
            journal.write_text(json.dumps(SEEDED_CANDIDATE_RECEIPT) + "\n")

            passed, detail = check_result(check, obs, workspace, "main", [])
            self.assertTrue(passed, detail)
            problems = []
            records = candidate_browser(workspace, problems)
            self.assertEqual(problems, [])
            self.assertEqual(len(records), 1)
            self.assertEqual(
                records[0]["observations"], [{"capture": "0-seeded-check"}]
            )

            broken_app = app.read_text().replace(
                "draft[key] = era;",
                "void era;",
            )
            app.write_text(broken_app)
            passed, detail = check_result(check, obs, workspace, "main", [])
            self.assertFalse(passed, detail)
            self.assertIn("Saved edit did not persist across reload", detail)

        with make_workspace(SOURCE, case) as workspace:
            html = workspace.file("app/index.html")
            html_text = html.read_text()
            select_block = (
                '<div class="form-grid">'
                '<label class="field">Introduced in'
                '<select id="introduced-select"></select></label>'
                '<div class="field"><span id="ret-lbl">Retired after</span>'
                '<select id="retired-select" aria-labelledby="ret-lbl">'
                "</select></div></div>"
            )
            start = html_text.index('<div class="era-picker-group">')
            end = html_text.index('<p id="form-error"')
            updated_html = (
                (html_text[:start] + select_block + "\n" + html_text[end:])
                .replace(
                    '<div id="dialog-backdrop" class="dialog-backdrop" hidden>\n'
                    '    <section id="entry-dialog" class="dialog" role="dialog" '
                    'aria-modal="true" aria-labelledby="dialog-title">',
                    '<dialog id="entry-dialog" class="dialog" '
                    'aria-labelledby="dialog-title">',
                )
                .replace("    </section>\n  </div>", "  </dialog>")
            )
            html.write_text(updated_html)
            app = workspace.file("app/app.mjs")
            app.write_text(
                app.read_text()
                .replace(
                    "const backdrop = document.querySelector('#dialog-backdrop');",
                    "const dialog = document.querySelector('#entry-dialog');",
                )
                .replace(
                    "void ERAS;",
                    "const introSel = document.querySelector('#introduced-select');\n"
                    "const retSel = document.querySelector('#retired-select');\n"
                    "for (const sel of [introSel, retSel]) {\n"
                    "  sel.replaceChildren(...ERAS.map(e => { const o = "
                    "document.createElement('option'); o.value = e; "
                    "o.textContent = e; return o; }));\n}",
                )
                .replace(
                    "  backdrop.hidden = false;",
                    "  introSel.value = draft.introduced;\n"
                    "  retSel.value = draft.retired;\n"
                    "  dialog.showModal();",
                )
                .replace("backdrop.hidden = true;", "dialog.close();")
                .replace("!backdrop.hidden", "dialog.open")
                .replace(
                    "  draft.status = statusInput.value;",
                    "  draft.status = statusInput.value;\n"
                    "  draft.introduced = introSel.value;\n"
                    "  draft.retired = retSel.value;",
                )
            )
            passed, detail = check_result(check, obs, workspace, "main", [])
            self.assertTrue(passed, detail)
            problems = []
            self.assertEqual(candidate_browser(workspace, problems), [])
            self.assertEqual(problems, [])


if __name__ == "__main__":
    unittest.main()
