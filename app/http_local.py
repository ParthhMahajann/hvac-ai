from flask import Flask, request, jsonify, send_from_directory, Response, session
from functools import wraps
import inspect
from pathlib import Path
class HTTPException(Exception):
    def __init__(self,status_code,detail):self.status_code=status_code;self.detail=detail
def Header(default):return default
def Depends(fn):return fn
def StreamingResponse(content,media_type,headers):return Response(content,mimetype=media_type,headers=headers)
class StaticFiles:
    def __init__(self,directory,html):self.directory=directory
class LocalAPI(Flask):
    def __init__(self,title):super().__init__(__name__,static_folder=None);self.register_error_handler(HTTPException,lambda e:(jsonify(detail=e.detail),e.status_code))
    def _route(self,path,method):
        import re
        path=re.sub(r'\{(\w+)\}',r'<\1>',path)
        def deco(fn):
            @wraps(fn)
            def call(**kw):
                for name,param in inspect.signature(fn).parameters.items():
                    if name in kw:continue
                    if name=='s':kw[name]=param.default(session.get('branch','CLT'),session.get('role','owner'))
                    elif name=='a':
                        try:kw[name]=param.annotation.model_validate(request.get_json())
                        except Exception as e:raise HTTPException(422,'Invalid action payload') from e
                    elif name in request.args:
                        try:kw[name]=param.annotation(request.args[name])
                        except Exception:raise HTTPException(422,'Invalid query parameter')
                try:return fn(**kw)
                except (ValueError,TypeError,KeyError) as e:raise HTTPException(422,'Invalid input: '+str(e))
            self.add_url_rule(path,fn.__name__,call,methods=[method]);return fn
        return deco
    def get(self,path):return self._route(path,'GET')
    def post(self,path):return self._route(path,'POST')
    def mount(self,path,static,name):
        @self.route('/')
        @self.route('/<path:filename>')
        def assets(filename='index.html'):return send_from_directory(static.directory,filename)
