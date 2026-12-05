"""Bounded ASGI request buffering, including chunked requests without a length."""
from starlette.responses import JSONResponse


class RequestLimitMiddleware:
    def __init__(self, app, limit=16384):
        self.app, self.limit = app, limit

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            return await self.app(scope, receive, send)
        headers = dict(scope.get('headers', []))
        try:
            length = int(headers.get(b'content-length', b'0'))
            if length < 0: raise ValueError()
        except ValueError:
            return await JSONResponse({'message':'Invalid request length'},status_code=400)(scope,receive,send)
        if length > self.limit or len(scope.get('query_string',b'')) > 4096:
            return await JSONResponse({'message':'Request too large'},status_code=413)(scope,receive,send)
        chunks=[];total=0
        while True:
            message=await receive()
            if message['type']=='http.disconnect':return
            chunk=message.get('body',b'');total+=len(chunk)
            if total > self.limit:
                return await JSONResponse({'message':'Request too large'},status_code=413)(scope,receive,send)
            chunks.append(chunk)
            if not message.get('more_body',False):break
        body=b''.join(chunks);del chunks
        consumed=False
        async def bounded_receive():
            nonlocal consumed
            if consumed:return await receive()
            consumed=True
            return {'type':'http.request','body':body,'more_body':False}
        await self.app(scope,bounded_receive,send)
