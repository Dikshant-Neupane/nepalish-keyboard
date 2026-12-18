import json, subprocess, hashlib, base64, glob, os
TEAM='team_F6EDmpCzVm1cBYc7kGM2eVQm'
def call(name,args):
    r=subprocess.run(['/opt/hatch/bin/vercel','call-tool','--name',name,
                      '--arguments-json',json.dumps(args)],capture_output=True,text=True)
    if r.returncode!=0:
        print(name,'FAILED',r.stdout[-1500:],r.stderr[-1500:]); raise SystemExit(1)
    return r.stdout
names=['index.html','app.js','manifest.json','vercel.json']+sorted(
    [os.path.basename(p) for p in glob.glob('web/*.part')],
    key=lambda x:(x.split('-')[0],int(x.split('-')[1].split('.')[0])))
files=[]
for name in names:
    data=open(f'web/{name}','rb').read()
    sha=hashlib.sha1(data).hexdigest()
    out=call('upload_file',{'teamId':TEAM,'xVercelDigest':sha,'contentLength':len(data),
                            'requestBody':base64.b64encode(data).decode()})
    print('uploaded',name,len(data),sha[:8])
    files.append({'file':name,'sha':sha,'size':len(data)})
args={'teamId':TEAM,'forceNew':'1','requestBody':{'name':'nepalish-keyboard',
  'target':'production','files':files,
  'projectSettings':{'framework':None,'buildCommand':None,'installCommand':None,'outputDirectory':None}}}
out=call('create_deployment',args)
print(out[-5000:])
open('artifacts/deploy.json','w').write(out)
