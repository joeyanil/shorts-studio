import subprocess,time,json,os,urllib.request
from playwright.sync_api import sync_playwright
env=dict(os.environ,WRANGLER_SEND_METRICS='false',CI='1')
subprocess.run('rm -rf .wrangler/state; npx wrangler d1 migrations apply tibeb-kss --local',shell=True,env=env,stdout=subprocess.DEVNULL,check=True)
srv=subprocess.Popen('npx wrangler dev --port 8787',shell=True,env=env,stdout=open('srv.log','w'),stderr=subprocess.STDOUT,start_new_session=True)
B='http://localhost:8787';S='shots';os.makedirs(S,exist_ok=True)
try:
    for _ in range(60):
        try: urllib.request.urlopen(B+'/api/config',timeout=2);break
        except Exception: time.sleep(1)
    with sync_playwright() as p:
        b=p.chromium.launch()
        def ctx(): return b.new_context(viewport={'width':400,'height':860},device_scale_factor=3,base_url=B)
        def api(c,m,path,**kw):
            r=c.request.fetch(path,method=m,headers={'x-tibeb':'1'},**kw)
            try: return r.json()
            except Exception: return {}
        def shot(pg,n,w=1100): pg.wait_for_timeout(w);pg.screenshot(path=f'{S}/{n}.png');print(n,pg.inner_text('body')[:90].replace('\n',' '))
        o,t=ctx(),ctx()
        api(o,'POST','/api/auth/login',data={'email':'owner@kilinto.test','password':'owner-test-password'})
        inv=api(o,'POST','/api/owner/invites')
        api(t,'POST','/api/auth/teacher/signup',data={'token':inv['token'],'email':'demo@school.test','password':'Correct-Horse-42'})
        api(t,'PATCH','/api/me/teacher-profile',data={'first':'Hana','last':'Tesfaye','gender':'Female','groups':{'9':{'subjects':[{'k':'biology'}],'sections':['A']}}})
        lesson=open('test/browser/lesson.txt','rb').read()
        tp=t.new_page();tp.goto('/t/new');shot(tp,'t_new',1800)
        L=api(t,'POST','/api/lessons',multipart={'file':{'name':'Cell Division.txt','mimeType':'text/plain','buffer':lesson},'meta':json.dumps({'group':'9','subject':'biology','sections':['A'],'count':6})})
        tp.goto('/t/lesson/'+L['id']);tp.wait_for_timeout(500);tp.screenshot(path=S+'/t_gen.png')
        for i in range(60):
            L=api(t,'GET','/api/lessons/'+L['id'])
            if L.get('status')!='generating':break
            time.sleep(.6)
        api(t,'POST',f"/api/lessons/{L['id']}/approve");L=api(t,'POST',f"/api/lessons/{L['id']}/publish")
        print('lesson',L.get('status'),len(L.get('questions',[])))
        T={q['text']:q['options'][q['answer']] for q in api(t,'GET','/api/lessons/'+L['id'])['questions']}
        tp.goto('/t/lesson/'+L['id']);shot(tp,'t_review',3000)
        def student(first,last,g,shots=False,wrong=()):
            c=ctx();s=c.new_page();s.goto('/');s.wait_for_timeout(1500)
            if shots: shot(s,'s_welcome')
            s.click('text=Continue as a guest');s.wait_for_timeout(700)
            s.fill('#fn',first);s.fill('#ln',last);s.click(f'[data-gender="{g}"]');s.click('[data-grade="9"]');s.click('#sec')
            try: s.click('#sec-list li:has-text("A")',timeout=3000)
            except Exception: s.click('[role=option]')
            if shots: shot(s,'s_setup')
            s.click('#go');s.click('#cfYes');s.wait_for_timeout(900);s.click('text=Show me my topics')
            if shots: shot(s,'s_home',1800)
            s.goto('/topic/'+L['id']);
            if shots: shot(s,'s_topic',1800)
            s.wait_for_timeout(600);s.click('text=/Start practice|Practice|Continue/')
            n=0
            for rnd in range(2 if shots else 1):
                for i in range(12):
                    try: q=s.inner_text('.q-text',timeout=2500).strip()
                    except Exception: break
                    opts=s.query_selector_all('.opt');right=[x for x in opts if T.get(q,'?') in x.inner_text()]
                    bad=n in wrong
                    pick=[x for x in opts if x not in right][0] if bad else (right or opts)[0]
                    if shots and n==0: shot(s,'s_question')
                    pick.click()
                    if shots and n==0: shot(s,'s_picked',300)
                    s.click('[data-act="check"]');s.wait_for_timeout(600)
                    if shots and n==0: shot(s,'s_right')
                    if shots and bad and n==1: shot(s,'s_wrong')
                    s.click('[data-act="next"]');s.wait_for_timeout(500);n+=1
                if shots: shot(s,f's_result{rnd}',1800)
                a=s.query_selector('[data-act="again"]')
                if not a:break
                a.click();s.wait_for_timeout(700)
            if shots:
                for name,path in [('s_note',f"/topic/{L['id']}/note"),('s_after','/topic/'+L['id']),('s_progress','/progress'),('s_tests','/tests')]:
                    s.goto(path);shot(s,name,1800)
            c.close()
        student('Sara','Alemu','Female',True,wrong=(1,))
        for f,l,g,w in [('Abel','Kebede','Male',(0,1,2,3,4,5)),('Liya','Bekele','Female',(1,2,4)),('Dawit','Haile','Male',(0,2,4))]:
            student(f,l,g,False,w)
        for name,path in [('t_lessons','/t/lessons'),('t_insights','/t/insights')]:
            tp.goto(path);shot(tp,name,3500)
        b.close()
finally:
    os.killpg(srv.pid,15)
