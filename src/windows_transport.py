"""Windows event transport. Uses the same Invoke-RestMethod client as manual probe.
Only sends credentials to the exact authorised event URL, through stdin, never argv.
"""
import base64, json, os, subprocess, urllib.error
from pathlib import Path
EVENT_URL = 'https://api-3cf4b59f.bharatgen.com/v1/embeddings'
PS = r'''
$ErrorActionPreference = 'Stop'
[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false)
try {
  $r = [Console]::In.ReadToEnd() | ConvertFrom-Json
  $h = @{}; if ($r.key) { $h.Authorization = 'Bearer ' + $r.key }
  $body = [System.Text.Encoding]::UTF8.GetBytes([string]$r.body)
  $res = Invoke-RestMethod -Uri 'https://api-3cf4b59f.bharatgen.com/v1/embeddings' -Method Post -Headers $h -ContentType 'application/json' -Body $body -TimeoutSec 30 -MaximumRedirection 0
  [Console]::WriteLine((@{ok=$true; result=$res} | ConvertTo-Json -Depth 12 -Compress))
} catch {
  $status = 0
  if ($_.Exception.Response) { try { $status = [int]$_.Exception.Response.StatusCode } catch {} }
  [Console]::WriteLine((@{ok=$false; status=$status} | ConvertTo-Json -Compress))
}
'''

def post(url, key, payload):
    if url != EVENT_URL:
        raise ValueError('Windows transport restricted to official event URL')
    executable = Path(os.environ.get('SystemRoot', r'C:\Windows')) / 'System32' / 'WindowsPowerShell' / 'v1.0' / 'powershell.exe'
    encoded = base64.b64encode(PS.encode('utf-16le')).decode('ascii')
    envelope = json.dumps({'key':key, 'body':json.dumps(payload,ensure_ascii=False,separators=(',',':'))},ensure_ascii=True).encode('ascii')
    env = dict(os.environ); env.pop('PARAM_API_KEY',None)
    try:
        p = subprocess.run([str(executable),'-NoLogo','-NoProfile','-NonInteractive','-EncodedCommand',encoded], input=envelope, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=45, env=env, creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    except (OSError, subprocess.TimeoutExpired) as e:
        raise urllib.error.URLError('PowerShell transport unavailable or timed out') from None
    try:
        reply=json.loads(p.stdout.decode('utf-8-sig'))
    except (ValueError,UnicodeError):
        raise urllib.error.URLError('PowerShell transport returned an invalid response') from None
    if not reply.get('ok'):
        status=int(reply.get('status') or 0)
        if status: raise urllib.error.HTTPError(url,status,'PowerShell HTTP error',None,None)
        raise urllib.error.URLError('PowerShell could not reach the event API')
    return reply['result']
