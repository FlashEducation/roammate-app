"""Last dive before a flight. The hours are Divers Alert Network's published minimums, read January 1, 2027."""
NOFLY = '''
<form class="tool" id="nofly" aria-label="Last dive before a flight">
 <div class="pair"><div><label for="fday">Your flight leaves on</label><input type="date" id="fday"></div><div><label for="ftime">At</label><input type="time" id="ftime" value="11:00"></div></div>
 <label for="dives" style="display:block;margin-top:14px">What diving will you have done?</label><select id="dives"><option value="18">Several dives, or several days of diving</option><option value="12">One dive, with no decompression stop</option><option value="0">Any dive with decompression stops</option></select>
 <p id="surface" role="status" style="margin:12px 0 0"></p>
</form>
<script>
{
const $=i=>document.getElementById(i),H=36e5,now=new Date,pad=n=>String(n).padStart(2,'0'),iso=t=>{const d=new Date(t);return d.getUTCFullYear()+'-'+pad(d.getUTCMonth()+1)+'-'+pad(d.getUTCDate())};
$('fday').value=iso(Date.UTC(now.getFullYear(),now.getMonth(),now.getDate()+14));
/* clock times at the place you're diving, so no time zones */
const say=t=>new Date(t).toLocaleString('en-US',{timeZone:'UTC',weekday:'long',month:'long',day:'numeric',hour:'numeric',minute:'2-digit'}),B=t=>Object.assign(document.createElement('strong'),{textContent:t});
const show=()=>{const t=Date.parse($('fday').value+'T'+$('ftime').value+'Z'),h=+$('dives').value;
 if(isNaN(t)){$('surface').textContent='Fill in the day and the time.';return}
 if(!h)$('surface').replaceChildren(B('Ask your dive center or a dive doctor.'),' There’s little research on this, and Divers Alert Network only says to wait much longer than 18 hours. Be out of the water well before '+say(t-24*H)+'.');
 else $('surface').replaceChildren('Finish your last dive by ',B(say(t-24*H)),'. That leaves 24 hours, with some room to spare. The shortest wait the guidelines suggest is '+h+' hours, which would be '+say(t-h*H)+'.')};
$('nofly').oninput=show;$('nofly').onsubmit=e=>e.preventDefault();show();
}
</script>'''
