const categories=[
 {id:'cpu',name:'处理器',icon:'◉',desc:'决定运算能力',items:[['Intel Core i3-14100',899],['AMD Ryzen 5 7500F',1099],['Intel Core i5-14600KF',1899],['AMD Ryzen 7 9700X',2599]]},
 {id:'gpu',name:'显卡',icon:'▰',desc:'影响游戏与图形性能',items:[['集成显卡',0],['NVIDIA RTX 4060',2299],['AMD RX 7700 XT',3199],['NVIDIA RTX 4070 SUPER',4699]]},
 {id:'ram',name:'内存',icon:'▤',desc:'多任务建议 32GB',items:[['16GB DDR5',299],['32GB DDR5',549],['64GB DDR5',999]]},
 {id:'storage',name:'固态硬盘',icon:'▱',desc:'系统与软件的存储空间',items:[['1TB NVMe SSD',399],['2TB NVMe SSD',699],['4TB NVMe SSD',1399]]},
 {id:'board',name:'主板',icon:'▦',desc:'连接并支持各项硬件',items:[['入门级主板',599],['主流级主板',999],['高端级主板',1699]]},
 {id:'psu',name:'电源',icon:'ϟ',desc:'为整机稳定供电',items:[['550W 80+ 铜牌',299],['650W 80+ 金牌',499],['850W 80+ 金牌',799]]},
 {id:'case',name:'机箱',icon:'▣',desc:'散热与桌面风格',items:[['简约中塔机箱',299],['网孔风道机箱',399],['全景海景房机箱',599]]}
];
const presets={office:{cpu:0,gpu:0,ram:0,storage:0,board:0,psu:0,case:0},gaming:{cpu:1,gpu:1,ram:1,storage:0,board:1,psu:1,case:1},creator:{cpu:3,gpu:3,ram:2,storage:1,board:2,psu:2,case:2}};
const STORAGE_KEY='pc-builder-selection';
function loadSelection(){try{const saved=JSON.parse(localStorage.getItem(STORAGE_KEY));return saved&&categories.every(c=>Number.isInteger(saved[c.id])&&saved[c.id]>=0&&saved[c.id]<c.items.length)?saved:{...presets.office}}catch{return{...presets.office}}}
let selected=loadSelection();const parts=document.querySelector('#parts');const toast=document.querySelector('#toast');let toastTimer;
function matchingPreset(){return Object.keys(presets).find(k=>categories.every(c=>presets[k][c.id]===selected[c.id]))}
function syncPresetButtons(){const match=matchingPreset();document.querySelectorAll('.preset[data-preset]').forEach(x=>x.classList.toggle('active',x.dataset.preset===match))}
function render(){parts.innerHTML=categories.map(c=>`<div class="part"><div class="part-icon">${c.icon}</div><div><label>${c.name}</label><small>${c.desc}</small></div><select data-id="${c.id}" aria-label="选择${c.name}">${c.items.map(([name,price],i)=>`<option value="${i}" ${selected[c.id]===i?'selected':''}>${name} · ¥${price.toLocaleString('zh-CN')}</option>`).join('')}</select></div>`).join('');parts.querySelectorAll('select').forEach(s=>s.addEventListener('change',()=>{selected[s.dataset.id]=Number(s.value);update()}));update()}
function getBuildText(){const lines=categories.map(c=>{const [name,price]=c.items[selected[c.id]];return `${c.name}：${name}（¥${price.toLocaleString('zh-CN')}）`});lines.push(`预计总价：${document.querySelector('#total').textContent}`);return `我的装机清单\n${lines.join('\n')}`}
function update(){let total=0;document.querySelector('#summary').innerHTML=categories.map(c=>{const [name,price]=c.items[selected[c.id]];total+=price;return `<div class="summary-row"><span>${c.name} · ${name}</span><span>¥${price.toLocaleString('zh-CN')}</span></div>`}).join('');document.querySelector('#total').textContent=`¥${total.toLocaleString('zh-CN')}`;const budget=Number(document.querySelector('#budget').value);const status=document.querySelector('#budget-status');if(!budget){status.textContent='输入预算后会提示是否超出。';status.classList.remove('over-budget')}else if(total>budget){status.textContent=`超出预算 ¥${(total-budget).toLocaleString('zh-CN')}`;status.classList.add('over-budget')}else{status.textContent=`预算内，还剩 ¥${(budget-total).toLocaleString('zh-CN')}`;status.classList.remove('over-budget')}syncPresetButtons();try{localStorage.setItem(STORAGE_KEY,JSON.stringify(selected))}catch{}}
document.querySelectorAll('.preset[data-preset]').forEach(b=>b.addEventListener('click',()=>{selected={...presets[b.dataset.preset]};render()}));
document.querySelector('#randomize').addEventListener('click',()=>{selected=Object.fromEntries(categories.map(c=>[c.id,Math.floor(Math.random()*c.items.length)]));render();showToast('已生成随机配置')});
document.querySelector('#reset').addEventListener('click',()=>{selected={...presets.office};render()});
document.querySelector('#budget').addEventListener('input',update);
function legacyCopy(text){const input=document.createElement('textarea');input.value=text;input.style.position='fixed';input.style.opacity='0';document.body.append(input);input.select();let ok=false;try{ok=document.execCommand('copy')}catch{}input.remove();return ok}
function showToast(message){toast.textContent=message;clearTimeout(toastTimer);toastTimer=setTimeout(()=>{toast.textContent=''},2000)}
document.querySelector('#copy').addEventListener('click',async()=>{const text=getBuildText();let copied=false;try{if(navigator.clipboard?.writeText){await navigator.clipboard.writeText(text);copied=true}}catch{}if(!copied)copied=legacyCopy(text);showToast(copied?'已复制到剪贴板':'复制失败，请检查浏览器权限')});
document.querySelector('#download').addEventListener('click',()=>{const file=new Blob([getBuildText()],{type:'text/plain;charset=utf-8'});const url=URL.createObjectURL(file);const link=document.createElement('a');link.href=url;link.download='我的装机清单.txt';link.style.display='none';document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);showToast('配置清单已下载')});
render();
