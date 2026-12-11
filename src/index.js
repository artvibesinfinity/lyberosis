// lyberosis.asia runs the new Lyberosis site on our own server since 2026-12-11, so this old workers.dev
// link sends every visitor to the same address there; the new site redirects the old Haravan addresses itself.
// The static copy of the Haravan shop this Worker used to serve is still in public/, just no longer deployed.
export default {
  fetch(request) {
    const url = new URL(request.url);
    return Response.redirect('https://lyberosis.asia' + url.pathname + url.search, 301);
  },
};
