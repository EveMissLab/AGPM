# AGPM · EveMissLab sister-site launch draft v0.1

Proposed hostname: `agpm.evemisslab.com`. This is a standalone child-site draft, not a deployed service. English and Traditional Chinese, with a language chooser and a separate Moser case in each language. Future cases and the scientific/digital-twin roadmap are explicitly distinguished from checked results.

## Local build / preview

```sh
python build.py
python -m http.server 8791 --directory dist
```

The builder uses the Python standard library only. It checks the HYB50 rational polygon area and internal links, then generates HTML, CSS, a machine-readable case record, sitemap, robots, llms.txt and headers. It does not rerun the 31,480-leaf proof or Lean compilation; case metrics are attributed to the pinned source commit. The continuous geometry bridge and second independent replay remain open publication obligations. Source links may require GitHub access. No third-party artifacts or private material are copied into `dist/`.

## Deployment gate (local operator, after approval)

1. Review text, source visibility, licences, independent certificate audit, and the release status. Public downloads and manuscript are intentionally not published in this draft. Check the proposed custom hostname and Cloudflare account/zone permissions.
2. Run `python build.py` and preview both languages. Deploy only `dist/` to an independent assets-only Cloudflare Worker with `npx wrangler deploy` from this directory. Do not change the existing apex Pages project. Do not deploy if the hostname is already assigned to another service.
3. Smoke-test the new HTTPS hostname, language and case routes, `data/cases.json`, sitemap, headers, and public link permissions.
4. Only after the child is live, register the AGPM row in both language groups in the parent `src/content.py`, add its accent `#17685d` (dark `#8fd9c4`) to the parent stylesheet, rebuild and test the parent and deploy using its established workflow. AMRAL reciprocal link is optional and separate. Do not merge the research branches or alter their evidence during site deployment.

Suggested parent index group: Auditable computation. English description: A research framework for geometric and algebraic proof, replayable certificates, and cross-domain proof obligations. 中文：幾何代數證明、可重播證書與跨域證明責任的研究框架。
