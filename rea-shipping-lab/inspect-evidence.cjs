const fs = require('node:fs');
const report = JSON.parse(fs.readFileSync('evidence.json','utf8'));
const bundle = JSON.parse(fs.readFileSync(report.evidence_bundle.path,'utf8'));
const graph = bundle.records[0].normalized_result.semantic_graph;
for (const node of graph.nodes.filter(node => node.kind === 'function')) {
  const { source, start, end } = node.evidence.location.value;
  console.log(node.label, source, start.line + '-' + end.line);
}
