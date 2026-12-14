#!/usr/bin/env python3
"""Drive a rendered page in headless Chrome and check what the design promises.
usage: test.py out/page.html   (the page needs at least 2 notes plus a gate)"""
import html as H, json, re, subprocess, sys
import os
CH = os.environ.get('CHROME') or '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'   # set CHROME to your browser binary elsewhere
JS = r'''
<script>
(async function(){
 const R=[], ok=(name,pass,got)=>R.push({name,pass:!!pass,got:String(got==null?'':got)}), $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
 const wait=ms=>new Promise(r=>setTimeout(r,ms)), P=window.__pp, N=P.notes.length;
 try{
 ok('one note is open at a time', $$('.note').length===1, $$('.note').length);
 ok('the counter comes from the data, not from the agent', $('.ct').textContent==='1 of '+N, $('.ct').textContent);
 ok('the first caret is off on the first note', $$('.note .car')[0].disabled && !$$('.note .car')[1].disabled);
 ok('nothing is filled before you pick', $$('.note .ch.on').length===0, $$('.note .ch.on').length);
 ok('the agent pick is first and marked suggested', $('.note .ch').querySelector('.sg'), $('.note .ch').textContent);
 ok('the anchor of the open note is outlined', $$('.hl').length>=1, $$('.hl').length);
 ok('the status line counts what needs you', $('.status .t').textContent===N+' things need you', $('.status .t').textContent);
 ok('the state is worked out from the proof', $$('.steps .now').length===1 && $('.steps .now').textContent==={plan:'Plan',working:'Working',done:'Review'}[P.stage], $('.steps').textContent);
 if(P.stage==='working') ok('each proven item is ticked while work goes on', $$('.tick').length===P.proven && P.proven>0, $$('.tick').length+' ticks');
 ok('your words stay folded until asked for', !$('.q') && !!$('.src'), $$('.q').length);
 $('.src').click(); ok('they open in place', !!$('.q')); $('.src').click();
 ok('the status card holds only the state and what needs you', $('.status').children.length===3 && !$('.status ul'), $('.status').children.length);
 ok('routine checks are one line until opened', !!$('#routine .fold') && $$('#routine li').length===0 && /routine check/.test($('#routine .fold').textContent), $('#routine').textContent);
 $('#routine .fold').click(); ok('opened, they are named with no order or findings', $$('#routine li').length>=1 && !$('#routine ol'), $$('#routine li').length); $('#routine .fold').click();
 {$('.note .ch').click();const ad=$$('.note .fold').find(e=>e.textContent==='Add a note');if(ad)ad.click();const ta=$('.note textarea');if(ta){ta.value='keep me';ta.dispatchEvent(new Event('input'));P.go(1,true);P.go(0,true);const tb=$('.note textarea');ok('a typed note is still there after moving to another question and back', !!tb&&tb.value==='keep me', tb?tb.value:'no box');}else ok('a typed note is still there after moving to another question and back', false, 'no box');const on=$('.note .ch.on');if(on)on.click();}
 ok('the kind of task is one label under the title, nothing more', !!$('#kind') && !$('#comes') && $('#kind').children.length===0, $('#kind')&&$('#kind').textContent);
 ok('requested and inferred are labelled from the data', $$('.req').length>0 && $$('.req').every(e=>e.textContent==='Requested by you'), $$('.req').length);
 const f=$('.note .fold');
 if(f && f.textContent.charAt(0)==='▸'){ f.click(); ok('the view opens in place inside our note', $('.note .slot') && $('.note .slot').children.length>0); }
 $('.note .ch').click();
 ok('a pick fills only that button', $$('.note .ch.on').length===1, $$('.note .ch.on').length);
 ok('the pick is remembered on the page', Object.keys(P.answers()).length===1, JSON.stringify(P.answers()));
 ok('a note can be added to any pick', $$('.note .fold').some(b=>b.textContent==='Add a note'));
 $$('.note .car')[1].click(); await wait(60);
 ok('the next caret opens the next note', $('.ct').textContent==='2 of '+N, $('.ct').textContent);
 {const want=P.notes[1].anchor.map(a=>a==='plan'?$('#doc'):document.querySelector('[data-a="'+a+'"]'));
  ok('the outline moves with it', $$('.hl').length===want.length && want.every(e=>e&&e.classList.contains('hl')), $$('.hl').length+' outlined, '+want.length+' wanted');}
 $('.note .ch.q2').click();
 ok('Needs follow-up opens the note field', !!$('.note textarea'));
 ok('one pick per note', $$('.note .ch.on').length===1, $$('.note .ch.on').length);
 P.go(N-1); await wait(60);
 ok('the last caret is off on the last note', $$('.note .car')[1].disabled);
 ok('the gate is drawn without the agent writing it', P.notes[N-1].gate===true, P.notes[N-1].ask);
 ok('the panel starts as a tab with the count', !$('#tab').hidden && $('#panel').hidden && $('#tab').textContent==='‹'+(N-2), $('#tab').textContent);
 $('#tab').click();
 ok('the panel lists only the asks, answered ones ticked', !$('#panel').hidden && $$('#panel .pr').length===N && $$('#panel .pr .sec').length===2, $$('#panel .pr').length+' rows, '+$$('#panel .pr .sec').length+' ticked');
 $('#panel .x').click();
 ok('the panel hides again', $('#panel').hidden);
 ok('the page does not scroll sideways', document.documentElement.scrollWidth<=window.innerWidth, document.documentElement.scrollWidth+' vs '+window.innerWidth);
 }catch(e){ ok('test ran to the end', false, e.message); }
 document.title='RESULT'+JSON.stringify(R); if(parent!==window)parent.postMessage(document.title,'*');
})();
</script>'''

def run(page, width=900):
    import os
    t = page.replace('.html', f'.test{width}.html')
    open(t, 'w').write('<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><style>[hidden]{display:none!important}</style><body style="margin:0">' + open(page).read() + JS)
    target, win = t, width
    if width < 520:  # headless Chrome will not lay out narrower than about 500px, so a phone width runs inside a frame
        target, win = t.replace('.html', '.frame.html'), 600
        open(target, 'w').write(f'<!doctype html><body style="margin:0"><script>onmessage=e=>{{document.title=e.data}}</script><iframe src="{os.path.basename(t)}" style="width:{width}px;height:1400px;border:0"></iframe>')
    out = subprocess.run([CH, '--headless=new', '--disable-gpu', '--allow-file-access-from-files', '--virtual-time-budget=5000', f'--window-size={win},1400', '--dump-dom', target], capture_output=True, text=True).stdout
    m = re.search(r'<title>RESULT(.*?)</title>', out, re.S)
    if not m: sys.exit('test did not finish: ' + out[:400])
    return json.loads(H.unescape(m.group(1)))

if __name__ == '__main__':
    bad = n = 0
    for w in (900, 390):
        for r in run(sys.argv[1], w):
            n += 1; bad += not r['pass']
            print(('pass ' if r['pass'] else 'FAIL ') + f"{w}px  {r['name']}" + ('' if r['pass'] else '  -> ' + r['got']))
    print(f'{n - bad} of {n} passed'); sys.exit(1 if bad else 0)
