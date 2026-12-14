// Source for highlight.mjs. It colors code the same way VS Code does.
//
// Dark slides use the VS Code "Dark+" theme. Light slides use "One Light".
// Daniel's original posts used these two themes in editor screenshots.
//
// To rebuild highlight.mjs after a change, run this in an empty folder:
//   npm install shiki@4.6.1 esbuild
//   NODE_PATH="$PWD/node_modules" npx esbuild <skill-dir>/scripts/highlight.src.mjs \
//     --bundle --minify --platform=node --format=esm --legal-comments=none \
//     --outfile=<skill-dir>/scripts/highlight.mjs
//
// Input (stdin):  {"language": "go", "code": "...", "dark": true}
// Output (stdout): {"lines": [[["text", "RRGGBB", italic], ...], ...]}
import { createHighlighterCore } from "shiki/core";
import { createOnigurumaEngine } from "shiki/engine/oniguruma";
import darkPlus from "shiki/themes/dark-plus.mjs";
import oneLight from "shiki/themes/one-light.mjs";

import asm from "shiki/langs/asm.mjs";
import c from "shiki/langs/c.mjs";
import cpp from "shiki/langs/cpp.mjs";
import csharp from "shiki/langs/csharp.mjs";
import css from "shiki/langs/css.mjs";
import diff from "shiki/langs/diff.mjs";
import docker from "shiki/langs/docker.mjs";
import elixir from "shiki/langs/elixir.mjs";
import go from "shiki/langs/go.mjs";
import graphql from "shiki/langs/graphql.mjs";
import hcl from "shiki/langs/hcl.mjs";
import html from "shiki/langs/html.mjs";
import http from "shiki/langs/http.mjs";
import ini from "shiki/langs/ini.mjs";
import java from "shiki/langs/java.mjs";
import javascript from "shiki/langs/javascript.mjs";
import json from "shiki/langs/json.mjs";
import jsonc from "shiki/langs/jsonc.mjs";
import jsx from "shiki/langs/jsx.mjs";
import kotlin from "shiki/langs/kotlin.mjs";
import lua from "shiki/langs/lua.mjs";
import make from "shiki/langs/make.mjs";
import nginx from "shiki/langs/nginx.mjs";
import proto from "shiki/langs/proto.mjs";
import python from "shiki/langs/python.mjs";
import regex from "shiki/langs/regex.mjs";
import ruby from "shiki/langs/ruby.mjs";
import rust from "shiki/langs/rust.mjs";
import scala from "shiki/langs/scala.mjs";
import shellscript from "shiki/langs/shellscript.mjs";
import shellsession from "shiki/langs/shellsession.mjs";
import sql from "shiki/langs/sql.mjs";
import swift from "shiki/langs/swift.mjs";
import terraform from "shiki/langs/terraform.mjs";
import toml from "shiki/langs/toml.mjs";
import tsx from "shiki/langs/tsx.mjs";
import typescript from "shiki/langs/typescript.mjs";
import wasm from "shiki/langs/wasm.mjs";
import xml from "shiki/langs/xml.mjs";
import yaml from "shiki/langs/yaml.mjs";
import zig from "shiki/langs/zig.mjs";

const PLAIN = ["text", "txt", "plain", "plaintext"];
const ALIASES = { golang: "go" };

// VS Code colors each nesting level of brackets differently. These are its
// default colors for dark and light themes. The originals show them.
const BRACKETS = {
  dark: ["FFD700", "DA70D6", "179FFF"],
  light: ["0431FA", "319331", "7B3814"],
};
const OPEN = "([{";
const CLOSE = ")]}";

function fail(message) {
  process.stderr.write(message + "\n");
  process.exit(1);
}

const request = JSON.parse(await new Response(process.stdin).text());
const theme = request.dark ? darkPlus : oneLight;
const ink = (color) => (color || theme.colors["editor.foreground"]).slice(1, 7).toUpperCase();
const name = ALIASES[request.language.toLowerCase()] || request.language.toLowerCase();

let lines;
if (PLAIN.includes(name)) {
  lines = request.code.split("\n").map((text) => (text ? [[text, ink(), false]] : []));
} else {
  const highlighter = await createHighlighterCore({
    themes: [theme],
    langs: [
      asm, c, cpp, csharp, css, diff, docker, elixir, go, graphql, hcl, html, http, ini, java,
      javascript, json, jsonc, jsx, kotlin, lua, make, nginx, proto, python, regex, ruby, rust,
      scala, shellscript, shellsession, sql, swift, terraform, toml, tsx, typescript, wasm, xml,
      yaml, zig,
    ],
    engine: createOnigurumaEngine(import("shiki/wasm")),
  });
  const known = highlighter.getLoadedLanguages();
  if (!known.includes(name)) {
    const list = [...known, ...Object.keys(ALIASES), "text"].sort().join(", ");
    fail(`Unknown code language "${request.language}". Use one of: ${list}.`);
  }
  const palette = BRACKETS[request.dark ? "dark" : "light"];
  let depth = 0;
  lines = highlighter
    .codeToTokensBase(request.code, { lang: name, theme: theme.name, includeExplanation: true })
    .map((line) => {
      const row = [];
      const push = (text, color, italic) => {
        const last = row[row.length - 1];
        if (last && last[1] === color && last[2] === italic) last[0] += text;
        else row.push([text, color, italic]);
      };
      for (const token of line) {
        const color = ink(token.color);
        const italic = Boolean(token.fontStyle & 1);
        for (const part of token.explanation) {
          // Brackets inside strings and comments are text, not structure.
          // The innermost scope decides, as in VS Code. Embedded code inside
          // a string, such as ${...} in JavaScript, counts as code again.
          const kind = part.scopes
            .map((s) => s.scopeName.match(/\b(string|comment|regexp?|meta\.embedded)\b/)?.[1])
            .filter(Boolean)
            .pop();
          const literal = Boolean(kind) && kind !== "meta.embedded";
          for (const ch of literal ? [part.content] : part.content.split(/([()[\]{}])/)) {
            if (!ch) continue;
            if (!literal && OPEN.includes(ch)) {
              push(ch, palette[depth++ % 3], false);
            } else if (!literal && CLOSE.includes(ch)) {
              depth = Math.max(0, depth - 1);
              push(ch, palette[depth % 3], false);
            } else {
              push(ch, color, italic);
            }
          }
        }
      }
      return row;
    });
}
process.stdout.write(JSON.stringify({ lines }));
