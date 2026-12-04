/* Invented demonstration data; no sponsor report values or identifiers. */
window.BrowserDemoTemplate = Array.from({length:10}, (_, i) => ({
 material_code:`DEMO-${i<5?'ALPHA':'BETA'}-${201+i}`, lot:`DEMO-LOT-${i<5?'ALPHA':'BETA'}`,
 date:i<5?'2038-04-12':'2038-04-19',specimen:201+i,condition:`Synthetic condition ${i<5?'ALPHA':'BETA'}`,
 method:'DEMO-METHOD',project:'Sample Materials Study',temperature:'33.5 C',
 note:'Synthetic demonstration values. Uniform and residual elongation are separate fields.',
 values:[['Area','mm^2',(0.67321+i*.00843).toFixed(5)],['Gauge length','mm',(10.241+i*.137).toFixed(3)],
 ['Upper plateau strength','MPa',String(391+i*8)],['Lower plateau strength','MPa',String(194+i*4)],
 ['Residual elongation','%',(.04+i*.013).toFixed(2)],['Tensile strength','MPa',String(1037+i*29)],
 ['Uniform elongation','%',(14.7+i*.8).toFixed(1)]].map(([name,unit,value])=>({name,unit,value}))
}));
