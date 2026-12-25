export async function onRequest(context) {
  const url = new URL(context.request.url);
  if (['GET', 'HEAD'].includes(context.request.method)) {
    const canonicalize = url.hostname === 'www.datahack.org.il';
    if (canonicalize) url.hostname = 'datahack.org.il';
    if (url.pathname === '/donate' || url.pathname === '/donate/') {
      url.pathname = '/';
      url.hash = 'donate';
      return Response.redirect(url.toString(), 301);
    }
    if (canonicalize) return Response.redirect(url.toString(), 308);
  }

  const response = await context.next();
  if (url.hostname === 'datahack.org.il') return response;
  const headers = new Headers(response.headers);
  headers.set('X-Robots-Tag', 'noindex, nofollow');
  return new Response(response.body, { status: response.status, statusText: response.statusText, headers });
}
