/* ==========================================================================
   CareerOS Export & Workspace JSON Portability Module
   ========================================================================== */
"use strict";

((root) => {
  const Constants =
    typeof module !== "undefined" && module.exports
      ? require("./constants.js")
      : root.CareerOSConstants;
  const Logic =
    typeof module !== "undefined" && module.exports
      ? require("./core_logic.js")
      : root.CareerOSLogic;

  const MAX_IMPORT_BYTES = 2 * 1024 * 1024;

  function downloadFile(filename, content, mimeType) {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  }

  function exportResumeMarkdown(state, trackTitle) {
    const markdown = Logic.buildResumeMarkdownText(state, trackTitle);
    downloadFile("careeros-resume.md", markdown, "text/markdown;charset=utf-8");
    return markdown;
  }

  function exportResumeHtml(state, trackTitle) {
    const htmlDoc = Logic.buildResumeHtmlDocument(state, trackTitle);
    downloadFile("careeros-resume.html", htmlDoc, "text/html;charset=utf-8");
    return htmlDoc;
  }

  function exportWorkspaceJson(state) {
    const snapshot = {
      ...(state || Constants.createDefaultState()),
      schemaVersion: 2,
      exportedAt: new Date().toISOString(),
    };
    const serialized = JSON.stringify(snapshot, null, 2);
    downloadFile("careeros-workspace.json", serialized, "application/json;charset=utf-8");
    return serialized;
  }

  async function readFileAsText(file) {
    if (typeof file.text === "function") {
      return file.text();
    }
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(String(reader.result || ""));
      reader.onerror = () => reject(new Error("Could not read selected file."));
      reader.readAsText(file);
    });
  }

  async function importWorkspaceJsonFile(file, onSuccess, onError) {
    try {
      if (!file) {
        throw new Error("No workspace file selected.");
      }
      if (typeof file.size === "number" && file.size > MAX_IMPORT_BYTES) {
        throw new Error("Workspace JSON file exceeds the 2 MB limit.");
      }
      const rawText = await readFileAsText(file);
      let parsed;
      try {
        parsed = JSON.parse(rawText);
      } catch {
        throw new Error("Invalid JSON syntax in selected workspace file.");
      }
      const normalized = Logic.validateImportedWorkspaceState(
        parsed,
        Constants.createDefaultState,
        Constants.DEFAULT_TRACK_META
      );
      if (typeof onSuccess === "function") {
        await onSuccess(normalized);
      }
      return normalized;
    } catch (err) {
      if (typeof onError === "function") {
        onError(err instanceof Error ? err : new Error(String(err)));
      }
      return null;
    }
  }

  const exported = {
    downloadFile,
    exportResumeMarkdown,
    exportResumeHtml,
    exportWorkspaceJson,
    importWorkspaceJsonFile,
  };

  root.CareerOSExport = exported;
  if (typeof module !== "undefined" && module.exports) {
    module.exports = exported;
  }
})(typeof globalThis !== "undefined" ? globalThis : window);
