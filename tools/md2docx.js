// Converts a Markdown report into a .docx file (A4) using the `docx` and `marked` packages.
// Usage: node tools/md2docx.js input.md output.docx "Document title"
// Supported: headings (#..###), paragraphs, **bold**, *italic*, `code`, links, bullet/numbered lists,
// tables, fenced code, images ![caption](path), blockquotes, and <!-- pagebreak -->.
'use strict';
const fs = require('fs');
const path = require('path');
const { marked } = require('marked');
const d = require('docx');

const [, , input, output, docTitle = 'Report'] = process.argv;
const baseDir = path.dirname(path.resolve(input));
const md = fs.readFileSync(input, 'utf8');
const tokens = marked.lexer(md);

const PAGE_W = 11906, MARGIN = 1300, CONTENT_W = PAGE_W - 2 * MARGIN; // DXA
const FONT = 'Arial', MONO = 'Courier New';
const children = [];

function decode(s) {
  return s.replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'");
}

// Inline tokens -> TextRun / ExternalHyperlink
function inline(toks, style = {}) {
  const out = [];
  for (const t of toks || []) {
    switch (t.type) {
      case 'strong': out.push(...inline(t.tokens, { ...style, bold: true })); break;
      case 'em': out.push(...inline(t.tokens, { ...style, italics: true })); break;
      case 'codespan': out.push(new d.TextRun({ text: decode(t.text), font: MONO, size: (style.size || 21) - 2, ...style, shading: { type: d.ShadingType.CLEAR, fill: 'F2F2F2', color: 'auto' } })); break;
      case 'link': out.push(new d.ExternalHyperlink({ link: t.href, children: inline(t.tokens, { ...style, color: '1F4E9A', underline: {} }).map(r => r) })); break;
      case 'br': out.push(new d.TextRun({ break: 1 })); break;
      case 'text': if (t.tokens) out.push(...inline(t.tokens, style)); else out.push(new d.TextRun({ text: decode(t.text), font: FONT, ...style })); break;
      case 'escape': out.push(new d.TextRun({ text: decode(t.text), font: FONT, ...style })); break;
      case 'html': break;
      case 'image': break;
      default: if (t.raw) out.push(new d.TextRun({ text: decode(t.raw), font: FONT, ...style }));
    }
  }
  return out;
}

function imageParagraphs(href, caption) {
  const file = path.resolve(baseDir, href);
  if (!fs.existsSync(file)) { console.error('Missing image', file); return [new d.Paragraph({ children: [new d.TextRun({ text: '[missing image: ' + href + ']', color: 'C00000' })] })]; }
  const buf = fs.readFileSync(file);
  // PNG size from header
  let w = 800, h = 600;
  if (buf.slice(1, 4).toString() === 'PNG') { w = buf.readUInt32BE(16); h = buf.readUInt32BE(20); }
  const maxW = 600, maxH = 760; // points-ish (pixels at 96 dpi in docx)
  let scale = Math.min(maxW / w, maxH / h, 1);
  const type = file.endsWith('.png') ? 'png' : 'jpg';
  return [
    new d.Paragraph({ alignment: d.AlignmentType.CENTER, spacing: { before: 120, after: 60 }, keepNext: true,
      children: [new d.ImageRun({ type, data: buf, transformation: { width: Math.round(w * scale), height: Math.round(h * scale) } })] }),
    new d.Paragraph({ alignment: d.AlignmentType.CENTER, spacing: { after: 200 },
      children: [new d.TextRun({ text: caption, italics: true, size: 18, font: FONT, color: '555555' })] }),
  ];
}

function paragraphFromTokens(toks, opts = {}) {
  // An image-only paragraph becomes a figure
  const imgs = (toks || []).filter(t => t.type === 'image');
  if (imgs.length && (toks || []).every(t => t.type === 'image' || (t.type === 'text' && !t.text.trim()))) {
    return imgs.flatMap(i => imageParagraphs(i.href, i.text));
  }
  return [new d.Paragraph({ spacing: { after: 120, line: 276 }, ...opts, children: inline(toks) })];
}

function list(t, level = 0) {
  const out = [];
  for (const item of t.items) {
    let first = true;
    for (const sub of item.tokens) {
      if (sub.type === 'text' || sub.type === 'paragraph') {
        const runs = inline(sub.tokens || [{ type: 'text', text: sub.text }]);
        if (item.task) runs.unshift(new d.TextRun({ text: item.checked ? '☑ ' : '☐ ', font: FONT }));
        out.push(new d.Paragraph({
          numbering: first ? { reference: t.ordered ? 'numbers' : 'bullets', level, instance: t.ordered ? listInstance : undefined } : undefined,
          indent: first ? undefined : { left: 720 * (level + 1) },
          spacing: { after: 60, line: 264 }, children: runs }));
        first = false;
      } else if (sub.type === 'list') {
        out.push(...list(sub, level + 1));
      }
    }
  }
  return out;
}
let listInstance = 0;

function table(t) {
  const n = t.header.length;
  // column widths proportional to longest text (bounded)
  const lens = t.header.map((h, i) => {
    const all = [h.text, ...t.rows.map(r => (r[i] || {}).text || '')];
    return Math.max(Math.min(Math.max(...all.map(s => s.length)), 60), 5) + 4;
  });
  const total = lens.reduce((a, b) => a + b, 0);
  const widths = lens.map(l => Math.floor(CONTENT_W * l / total));
  widths[n - 1] += CONTENT_W - widths.reduce((a, b) => a + b, 0);
  const border = { style: d.BorderStyle.SINGLE, size: 4, color: 'BFBFBF' };
  const borders = { top: border, bottom: border, left: border, right: border };
  const cell = (c, i, head) => new d.TableCell({
    width: { size: widths[i], type: d.WidthType.DXA }, borders,
    shading: head ? { type: d.ShadingType.CLEAR, fill: 'E8EEF7', color: 'auto' } : undefined,
    margins: { top: 50, bottom: 50, left: 80, right: 80 },
    children: [new d.Paragraph({ spacing: { after: 0 }, children: inline(c.tokens, { size: 17, bold: head || undefined }) })],
  });
  return new d.Table({
    width: { size: CONTENT_W, type: d.WidthType.DXA }, columnWidths: widths,
    rows: [new d.TableRow({ tableHeader: true, children: t.header.map((c, i) => cell(c, i, true)) }),
      ...t.rows.map(r => new d.TableRow({ cantSplit: true, children: r.map((c, i) => cell(c, i, false)) }))],
  });
}

for (const t of tokens) {
  switch (t.type) {
    case 'heading': {
      const lvl = [d.HeadingLevel.HEADING_1, d.HeadingLevel.HEADING_2, d.HeadingLevel.HEADING_3, d.HeadingLevel.HEADING_4][Math.min(t.depth, 4) - 1];
      if (t.depth === 1 && children.length) children.push(new d.Paragraph({ children: [new d.PageBreak()] }));
      children.push(new d.Paragraph({ heading: lvl, children: inline(t.tokens) }));
      break;
    }
    case 'paragraph': children.push(...paragraphFromTokens(t.tokens)); break;
    case 'list': listInstance++; children.push(...list(t)); children.push(new d.Paragraph({ spacing: { after: 60 }, children: [] })); break;
    case 'table': children.push(table(t)); children.push(new d.Paragraph({ spacing: { after: 120 }, children: [] })); break;
    case 'code':
      for (const line of t.text.split('\n')) {
        children.push(new d.Paragraph({ spacing: { after: 0, line: 240 }, shading: { type: d.ShadingType.CLEAR, fill: 'F4F4F4', color: 'auto' },
          children: [new d.TextRun({ text: line || ' ', font: MONO, size: 16 })] }));
      }
      children.push(new d.Paragraph({ spacing: { after: 120 }, children: [] }));
      break;
    case 'blockquote':
      for (const sub of t.tokens) if (sub.type === 'paragraph') children.push(new d.Paragraph({ indent: { left: 500 }, spacing: { after: 120 },
        border: { left: { style: d.BorderStyle.SINGLE, size: 12, color: '9DB3D9', space: 8 } }, children: inline(sub.tokens, { italics: true }) }));
      break;
    case 'html':
      if (/pagebreak/.test(t.raw)) children.push(new d.Paragraph({ children: [new d.PageBreak()] }));
      break;
    case 'hr': children.push(new d.Paragraph({ border: { bottom: { style: d.BorderStyle.SINGLE, size: 6, color: 'BFBFBF', space: 1 } }, spacing: { after: 160 }, children: [] })); break;
    case 'space': break;
    default: if (t.raw && t.raw.trim()) children.push(new d.Paragraph({ children: [new d.TextRun({ text: t.raw, font: FONT })] }));
  }
}

const levels = (fmt, text) => [0, 1, 2].map(l => ({ level: l, format: fmt, text: text(l), alignment: d.AlignmentType.LEFT,
  style: { paragraph: { indent: { left: 400 + l * 360, hanging: 300 } } } }));

const doc = new d.Document({
  title: docTitle, creator: 'Anuar Zholdybayev',
  styles: {
    default: { document: { run: { font: FONT, size: 21 } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 32, bold: true, color: '1F3A68' }, paragraph: { spacing: { before: 120, after: 200 }, keepNext: true, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 26, bold: true, color: '1F3A68' }, paragraph: { spacing: { before: 280, after: 120 }, keepNext: true, outlineLevel: 1 } },
      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 22, bold: true }, paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, outlineLevel: 2 } },
      { id: 'Heading4', name: 'Heading 4', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 21, bold: true, italics: true }, paragraph: { spacing: { before: 160, after: 60 }, keepNext: true, outlineLevel: 3 } },
    ],
  },
  numbering: { config: [
    { reference: 'bullets', levels: levels(d.LevelFormat.BULLET, l => ['•', '◦', '▪'][l]) },
    { reference: 'numbers', levels: levels(d.LevelFormat.DECIMAL, l => `%${l + 1}.`) },
  ] },
  sections: [{
    properties: { page: { size: { width: PAGE_W, height: 16838 }, margin: { top: 1200, bottom: 1200, left: MARGIN, right: MARGIN } } },
    headers: { default: new d.Header({ children: [new d.Paragraph({ alignment: d.AlignmentType.RIGHT, children: [new d.TextRun({ text: docTitle, size: 16, color: '808080', font: FONT })] })] }) },
    footers: { default: new d.Footer({ children: [new d.Paragraph({ alignment: d.AlignmentType.CENTER, children: [new d.TextRun({ children: ['Page ', d.PageNumber.CURRENT, ' of ', d.PageNumber.TOTAL_PAGES], size: 16, color: '808080', font: FONT })] })] }) },
    children,
  }],
});

d.Packer.toBuffer(doc).then(buf => { fs.writeFileSync(output, buf); console.log('wrote', output, children.length, 'blocks'); });
