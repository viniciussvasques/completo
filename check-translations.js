const fs = require('fs');

// Ler arquivos de tradução
const pt = JSON.parse(fs.readFileSync('./innexar-crm/frontend/src/lib/i18n/pt.ts', 'utf8').replace('export default', '').replace(';', ''));
const en = JSON.parse(fs.readFileSync('./innexar-crm/frontend/src/lib/i18n/en.ts', 'utf8').replace('export default', '').replace(';', ''));
const es = JSON.parse(fs.readFileSync('./innexar-crm/frontend/src/lib/i18n/es.ts', 'utf8').replace('export default', '').replace(';', ''));

console.log('🔍 Verificando traduções...\n');

// Função para verificar chaves aninhadas
function checkKeys(obj, prefix = '') {
  const keys = [];
  for (const [key, value] of Object.entries(obj)) {
    if (typeof value === 'object' && value !== null) {
      keys.push(...checkKeys(value, prefix + key + '.'));
    } else {
      keys.push(prefix + key);
    }
  }
  return keys;
}

// Obter todas as chaves
const ptKeys = checkKeys(pt);
const enKeys = checkKeys(en);
const esKeys = checkKeys(es);

// Verificar diferenças
const onlyInPt = ptKeys.filter(key => !enKeys.includes(key) || !esKeys.includes(key));
const onlyInEn = enKeys.filter(key => !ptKeys.includes(key) || !esKeys.includes(key));
const onlyInEs = esKeys.filter(key => !ptKeys.includes(key) || !enKeys.includes(key));

console.log(`📊 Estatísticas:`);
console.log(`Português: ${ptKeys.length} chaves`);
console.log(`Inglês: ${enKeys.length} chaves`);
console.log(`Espanhol: ${esKeys.length} chaves\n`);

if (onlyInPt.length > 0) {
  console.log('❌ Chaves que existem apenas em PT:', onlyInPt.length);
  onlyInPt.slice(0, 10).forEach(key => console.log(`  - ${key}`));
  if (onlyInPt.length > 10) console.log(`  ... e mais ${onlyInPt.length - 10} chaves`);
}

if (onlyInEn.length > 0) {
  console.log('❌ Chaves que existem apenas em EN:', onlyInEn.length);
  onlyInEn.slice(0, 10).forEach(key => console.log(`  - ${key}`));
  if (onlyInEn.length > 10) console.log(`  ... e mais ${onlyInEn.length - 10} chaves`);
}

if (onlyInEs.length > 0) {
  console.log('❌ Chaves que existem apenas em ES:', onlyInEs.length);
  onlyInEs.slice(0, 10).forEach(key => console.log(`  - ${key}`));
  if (onlyInEs.length > 10) console.log(`  ... e mais ${onlyInEs.length - 10} chaves`);
}

if (onlyInPt.length === 0 && onlyInEn.length === 0 && onlyInEs.length === 0) {
  console.log('✅ Todas as traduções estão sincronizadas!');
}

// Verificar chaves duplicadas dentro do mesmo arquivo
function findDuplicates(obj, prefix = '') {
  const seen = new Set();
  const duplicates = [];

  for (const key in obj) {
    const fullKey = prefix + key;
    if (seen.has(fullKey)) {
      duplicates.push(fullKey);
    } else {
      seen.add(fullKey);
    }
    if (typeof obj[key] === 'object' && obj[key] !== null) {
      duplicates.push(...findDuplicates(obj[key], fullKey + '.'));
    }
  }

  return duplicates;
}

const ptDuplicates = findDuplicates(pt);
const enDuplicates = findDuplicates(en);
const esDuplicates = findDuplicates(es);

if (ptDuplicates.length > 0) {
  console.log('\n❌ Duplicatas em PT:', ptDuplicates);
}
if (enDuplicates.length > 0) {
  console.log('\n❌ Duplicatas em EN:', enDuplicates);
}
if (esDuplicates.length > 0) {
  console.log('\n❌ Duplicatas em ES:', esDuplicates);
}
