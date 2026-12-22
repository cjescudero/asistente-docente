# Asistente docente / Teaching Assistant

[![Permanent Zenodo DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.23454378.svg)](https://doi.org/10.5281/zenodo.23454378) · [How to cite the plugin](#how-to-cite-the-plugin)

[Portable setup and migration](docs/PORTABLE.md)

English · [Español](README.md)

[Download the interactive guide](https://github.com/cjescudero/asistente-docente/releases/latest/download/ayuda-visual.html)
and open it in a browser. Choose **EN**, a task and your learning platform.
You can also ask “Show me a flowchart for returning grades in my LMS.”
The [platform guide](docs/OTROS-LMS.md) explains alternatives to the Moodle workflow.

Turn course materials into a linked course wiki, assignments, study notes, printable quizzes and individual Moodle feedback. Bring your existing course folder. You choose the sources, the language of the materials and which files students receive.

**Adapting the assistant for a study?** The [researcher guide](docs/RESEARCHER-GUIDE.md) maps all fifteen skills to their source files and shows how to test a change on a synthetic course.

## Install and start

1. **Install in your teaching environment.** Choose your route from the table below. The GitHub marketplace address is `https://github.com/cjescudero/asistente-docente`. The plugin identifier is `asistente-docente`.
2. **Open your course folder** and give the agent access. A locally available OneDrive or SharePoint folder also works. If your host does not automatically read project instructions, ask it to read the course's `AGENTS.md`.
3. Say **“Set up my course.”** The assistant checks the tools available for your course, explains what is missing and offers to install it with your permission where possible. If it cannot install a tool, it guides you step by step on Windows, macOS or Linux. You can defer optional tools. Ask **“What can I do next?”** at any point.

If your folder already contains teaching materials, the assistant offers three options in order of recommendation.

1. Organise the originals by content under **Teaching materials** to distinguish them from AI-generated work.
2. Move them under **Teaching materials** with all names and subfolders intact.
3. Leave them in place. The new folders will sit alongside your originals, which may make them harder to tell apart.

You review and approve the exact paths before anything moves. In an empty folder the assistant creates the [complete numbered layout](docs/PROYECTO-DOCENTE.md#portable-english-layout), including empty subfolders. It automatically writes course instructions to `AGENTS.md` if missing. You can add materials later, one at a time, in a ZIP or directly in the folder. When ready, ask **“Build my course map.”**

You can choose the conversation, folder and material languages separately. Try **“Talk to me in English, use Spanish folder names and write my handouts in English.”** See the [English folder layout](docs/PROYECTO-DOCENTE.md#portable-english-layout).

| Environment | How to install |
| --- | --- |
| ChatGPT in a managed workspace | Give the repository address to your workspace administrator. In the admin console they open **Plugins → Add → Import marketplace**, enter the repository address, leave the path empty, import it and enable the plugin. You can then install Teaching Assistant from your **workspace plugins**. Individual users can use the Codex route below. |
| Claude Cowork | Open **Cowork → Customize → Plugins → Add → Add marketplace → Add from a repository**. Enter the repository address. In **Discover**, select the plugin from that marketplace and click **Add**. Your organization may need to allow the repository. |
| Codex | Run `codex plugin marketplace add https://github.com/cjescudero/asistente-docente.git`. In Codex, open `/plugins`, select the marketplace and install the plugin. Start a new session in your course folder. |
| Claude Code | In Claude Code, run `/plugin marketplace add cjescudero/asistente-docente` and then `/plugin install asistente-docente@asistente-docente`. Start a new session in the course folder. |
| OpenCode 2.x | Download the full source archive or clone the repository outside your course. Add the absolute path to its `skills/` directory to your course's `opencode.json`. Use `{"skills":["/path/to/asistente-docente/skills"]}`. Merge with any existing settings and restart OpenCode. |

[GitHub source and downloads](https://github.com/cjescudero/asistente-docente/releases) · [Workspace marketplace administration](https://help.openai.com/en/articles/20001504-importing-and-syncing-plugin-marketplaces-from-github) · [Claude plugins](https://support.claude.com/en/articles/13837440-use-plugins-in-claude) · [OpenCode skills](https://opencode.ai/docs/skills/)

## Your first course

Try the [bilingual sample course](examples/bilingual-course/README.md). An English-speaking teacher uses a Spanish source about measurement to design a practical activity and a quiz.

| Ask the agent | What to expect |
| --- | --- |
| “Build my course map in English.” | Linked explanatory pages, source references, an offline HTML reader and a concept graph. Ask “What does the map say about measurement?” to consult it. |
| “I updated the slides. Which assignments and quiz questions might be affected?” | A review of affected materials and map pages. The assistant explains what it verified, what still needs checking and which decisions are yours. |
| “Design a measurement activity and a rubric.” | A dialogue about outcomes, evidence and resources, followed by a student brief and templates. The detailed rubric and marking guide are for the teacher. |
| “Grade these submissions using the rubric.” | Evidence-based feedback and a copy of your Moodle grading CSV with the approved grades and comments. For a cumulative gradebook supply the submissions, the current XLSX template (headers only) and a separate official roster. Each assignment has one current folder. Regrading starts from scratch. Offline worksheets still use CSV. |
| “Create a question bank from this unit.” | Questions linked to the source, with variants, suggested coverage and an editable GIFT bank. |
| “Prepare four printable quiz forms.” | Student forms, separate answer keys, one masked Moodle GIFT file with a category per form and a frozen manifest. Review and print the PDFs. Import the GIFT categories into Moodle, select the corresponding form and disable question and answer shuffling. |
| “Give my students feedback on this quiz.” | Supply the frozen manifest, Moodle's question-level results and the target gradebook/profile. Review the feedback CSV and check the original grades before and after import. |
| “Prepare study notes” or “Create a visual slide.” | Source-based notes or a single educational visual. If image generation is unavailable, the agent provides the design and prompt. |

**Keep using your usual editor.** The assistant first checks file metadata in the agreed folders when you work with the course in a new session. It tells you what changed and what it is checking, and warns you before work that may take a while. It examines only the sources needed for your task. You do not need to schedule anything on your devices. The [consistency review](docs/COHERENCIA.md) preserves previously distributed assessments and existing grades.

For quiz setup and feedback, ask **“Guide me through Moodle one step at a time.”** You perform each step in Moodle. The assistant explains what to select and waits for you to confirm what you see. Use one hidden quiz per form. Sort by question name, check every position and answer against the printout, and make the quiz available only when everything matches. When importing comments, map the original grade as well as the feedback to the same quiz.

You can say **“Speak to me in English and write the student handout in Spanish.”** Set a course-wide preference or change it for one task. The original source language, filenames and Moodle column headings are preserved.

To request a particular writing style, name it alongside the task. Try **“Design a lab activity and write the student instructions in plain technical English”** or **“Build the course wiki in plain Spanish.”** The English style draws on ASD-STE100 and adapts to your readers and subject. Both styles are optional. [Language and style choices](docs/LANGUAGES.md).

PDF export uses Python, Playwright and Chromium. For assistance, ask **“Check whether I can generate PDFs on this computer.”** If PDF generation is unavailable, you can review the editable source and HTML. Folder names describe the intended audience. Check actual file-sharing permissions before distributing student materials.

## Review handwritten scans

Ask “Digitise the complete exam and show me one uncertain reading at a time.” The digital document includes questions, answers, editable equations, tables and drawings. The [local reviewer](docs/MANUSCRITOS.md#english-quick-start) keeps teacher hints separate and requires explicit confirmation. Grading is a separate task.

Ask “Annotate the scans without regrading.” The [grading viewer](docs/ANOTACIONES.md#english-quick-start) lets you compare the original with red marks, edit margin notes and export one private PDF per exam.

Ask “Show the [grade overview](docs/RESUMEN.md#english-quick-start) without regrading.” Compare exercises, filter the distribution and inspect the evidence behind each score.

## Images in Codex

With ChatGPT sign-in, the built-in generator depends on your plan, model and settings. With an API key it may be unavailable even when Codex works. Setup checks the session without generating a paid test. Ask “Which image tools can I use here?” You can use an approved compatible account, authorise a separate billable API request, or take the prompt to another generator. Never paste a key into chat. [Troubleshooting](docs/INSTALACION.md#si-no-se-puede-generar-una-imagen)

## How to cite the plugin

Use the permanent Zenodo DOI to cite the project as a whole.

> Escudero, C. J. (2026). *Asistente docente / Teaching Assistant* [Software]. Zenodo. [https://doi.org/10.5281/zenodo.23454378](https://doi.org/10.5281/zenodo.23454378)

**BibTeX for the project**

```bibtex
@misc{escudero2026asistente,
  author    = {Escudero, Carlos J.},
  title     = {{Asistente docente / Teaching Assistant}},
  year      = {2026},
  publisher = {Zenodo},
  note      = {Software},
  doi       = {10.5281/zenodo.23454378},
  url       = {https://doi.org/10.5281/zenodo.23454378}
}
```
