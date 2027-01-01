"""Two couples each name a secret price for the better bedroom. The higher one gets it, at the price halfway between."""
BEDROOM = '''<form class="tool" id="tool" aria-label="Who gets the big bedroom">
<label for="rent">What does the whole place cost, for the whole stay?</label><input id="rent" type="number" inputmode="decimal" min="1" step="any" value="1600">
<div class="pair"><div><label for="a">Couple one</label><input id="a" value="Ana and Ben" maxlength="40" autocomplete="off"></div><div><label for="b">Couple two</label><input id="b" value="Chris and Dee" maxlength="40" autocomplete="off"></div></div>
<div id="turn"><p id="ask"></p><label for="bid">How much more would you pay to have the better bedroom?</label><input id="bid" type="number" inputmode="decimal" min="0" step="any" autocomplete="off"><p>For the whole stay, for the two of you together. Put 0 if you don’t mind.</p>
<p class="acts"><button type="submit" class="btn dark" id="lock">Hide it and pass the phone</button></p></div>
<div id="out" role="status"></div><p class="acts"><button type="button" class="btn plain" id="copy" hidden>Copy the result</button> <button type="button" class="btn plain" id="again" hidden>Start again</button></p><p id="said" role="status"></p></form>
<script>
{
const $=i=>document.getElementById(i),el=(t,p={})=>Object.assign(document.createElement(t),p),say=t=>{$('said').textContent=t},name=i=>$(i).value.trim()||(i==='a'?'Couple one':'Couple two'),m=x=>(Math.round(x*100)/100).toLocaleString('en-US',{minimumFractionDigits:Number.isInteger(Math.round(x*100)/100)?0:2,maximumFractionDigits:2});
let first=null,text='';
const turn=()=>{$('ask').replaceChildren(el('strong',{textContent:(first===null?name('a'):name('b'))+', your turn.'}),' '+(first===null?name('b'):name('a'))+', look away.');$('lock').textContent=first===null?'Hide it and pass the phone':'Show who gets it'};
const reset=()=>{first=null;text='';$('bid').value='';$('out').replaceChildren();$('turn').hidden=false;$('copy').hidden=$('again').hidden=true;say('');turn()};
['rent','a','b'].forEach(i=>$(i).addEventListener('input',()=>{if(i==='rent'||$('turn').hidden)reset();else turn()}));
$('tool').onsubmit=e=>{e.preventDefault();if($('turn').hidden)return;const R=+$('rent').value,v=$('bid').value===''?NaN:+$('bid').value;
 if(!(R>0))return say('Put in what the whole place costs first.');
 if(!(v>=0))return say('Put in a number. 0 is fine.');
 if(v>R)return say('That’s more than the whole house. Lovely, but try again.');
 say('');if(first===null){first=v;$('bid').value='';turn();$('bid').focus();return say('Hidden. Now pass the phone.')}
 const d=(first+v)/2,tie=first===v,aWins=tie?crypto.getRandomValues(new Uint8Array(1))[0]%2===0:first>v,w=name(aWins?'a':'b'),l=name(aWins?'b':'a'),hi=Math.round((R+d)*50)/100,lo=Math.round((R-hi)*100)/100,ul=el('ul');
 [[w,'the better bedroom, and '+m(hi)],[l,'the other bedroom, and '+m(lo)]].forEach(([n,t])=>{const li=el('li');li.append(el('strong',{textContent:n+': '}),t);ul.append(li)});
 const why=tie?'You both said the same, so we tossed a coin.':'The better room costs '+m(hi-lo)+' more. '+w+' would’ve paid more than that, and '+l+' would’ve settled for less. You both did better than your own number.';
 $('out').replaceChildren(el('h3',{textContent:'The big bedroom goes to '+w}),ul,el('p',{textContent:why}));
 text='Bedrooms are settled.\\n'+w+': the better bedroom, '+m(hi)+'.\\n'+l+': the other bedroom, '+m(lo)+'.\\nSplit on https://roamsquad.app/vacation-with-another-couple/';
 $('turn').hidden=true;$('copy').hidden=$('again').hidden=false};
$('again').onclick=reset;
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText(text);say('Copied.')}catch{say(text)}};turn();
}
</script>'''
