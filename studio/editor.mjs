import fs from 'node:fs/promises';
import { openComposition } from '@hyperframes/sdk';

const [action, file] = process.argv.slice(2);
if (!file || !['list','edit'].includes(action)) throw new Error('Expected list or edit and an index.html path');
const comp = await openComposition(await fs.readFile(file, 'utf8'));
try {
  if (action === 'list') {
    const elements = comp.getElements().map(e => ({
      id: e.scopedId || e.id, tag: e.tag || e.tagName || '',
      name: e.name || e.attributes?.['data-name'] || e.id,
      text: e.text || e.textContent || '',
      timing: e.timing || null,
    })).filter(e => e.id && !['script','style','html','body'].includes(e.tag)).slice(0, 350);
    process.stdout.write(JSON.stringify(elements));
  } else {
    let input = ''; for await (const chunk of process.stdin) input += chunk;
    const data = JSON.parse(input); const id = data.element;
    const elements = comp.getElements();
    if (!elements.some(e => (e.scopedId || e.id) === id)) throw new Error('That element no longer exists. Refresh the element list.');
    const target = elements.find(e => (e.scopedId || e.id) === id);
    if (data.text !== undefined && target.children?.length) throw new Error('This element contains other elements. Select the text element itself to preserve its children.');
    const styles = {};
    if (data.text !== undefined) comp.setText(id, String(data.text).slice(0, 2000));
    if (data.color) {
      if (!/^#[0-9a-f]{6}$/i.test(data.color)) throw new Error('Use a six-digit color.');
      styles.color = data.color;
    }
    if (data.fontSize !== undefined && data.fontSize !== '') {
      const size = Number(data.fontSize);
      if (!Number.isFinite(size) || size < 8 || size > 400) throw new Error('Font size must be 8-400.');
      styles.fontSize = `${size}px`;
    }
    for (const axis of ['left','top']) if (data[axis] !== undefined && data[axis] !== '') {
      const value = Number(data[axis]);
      if (!Number.isFinite(value) || Math.abs(value) > 8000) throw new Error('Position is outside the supported range.');
      styles[axis] = `${value}px`;
    }
    if (Object.keys(styles).length) comp.setStyle(id, styles);
    if (data.start !== undefined && data.start !== '') {
      const start = Number(data.start), duration = Number(data.duration);
      if (!Number.isFinite(start) || !Number.isFinite(duration) || start < 0 || duration <= 0 || start + duration > 300) throw new Error('Choose valid element timing.');
      comp.setTiming(id, {start, duration});
    }
    const updated = comp.serialize();
    await fs.writeFile(file + '.studio-tmp', updated);
    await fs.rename(file + '.studio-tmp', file);
    process.stdout.write(JSON.stringify({saved:true}));
  }
} finally { comp.dispose(); }
