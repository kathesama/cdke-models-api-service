# DEI-56 gateway extraction inventory

Source tree `f9403c44176436d127f6b4afdb08d3036e380c19`. Main baseline `9619752966f6389511ea3dc0616869a229aa6abd`. Each row records the
original blob and disposition. Review the candidate diff before copying a
mixed-purpose file. The approved PLAN names the target paths for adaptations.

- Start from the active DEI-56 branch and preserve its existing files.
  A path collision requires a reviewed merge at that path. The 72 existing
  Python bytecode cache files are generated and remain outside the candidate.
- Gateway code drops historical E5, generic completions and streaming.
  Adapt the mixed Compose and CI helpers to the isolated gateway package.
  Keep the archived remote GPU workflow as history.
- E5 source is a cloud reference. Apply the selected CPU-only GKE boundary.
  Treat the final questions and evaluations as sealed, with separate access.
- Before carrying evidence forward, inspect absolute paths, raw prompts,
  credentials, headers and logs. Link original source identities and retain
  sanitized-view hashes when applicable. Use an external secret file and
  never publish the tracked base environment values.
- Preserve the prior PostgreSQL volume and archive branch. This inventory
  authorizes no cross-repository writes, volume changes or cloud provisioning.

| Historical source path | Git blob | Intended destination or action |
|---|---|---|
| `.alisd/project.json` | `c42f422571b1377c79ebffbdd1dbcee18122da3a` | Historical only. Retain at the source revision. |
| `.dockerignore` | `1c17b28d2cfe907cd1cde09c674f33c0e75ac3af` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `.env.example` | `0ef3e54048f2efb0f07c9f168d638d135555afbb` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `.gitattributes` | `e147e1f55dbbd8f771c8abb058099f63e0aaf2f8` | Historical only. Retain at the source revision. |
| `.github/workflows/local-ci.yml` | `40a5efaca1169dd17babd1c715a9b2a34aaf01dd` | Historical only. Retain at the source revision. |
| `.github/workflows/local-gpu.yml` | `1566900d3c3775d51c841acc686ff857b4aca7e8` | Historical only. Retain at the source revision. |
| `.gitignore` | `6593f9e37d2fa67870143324592845ee5a23cbd2` | Historical only. Retain at the source revision. |
| `AGENTS.md` | `6ba4ee3d26eb23a726444470abf7d3ea221b6788` | Historical only. Retain at the source revision. |
| `CLAUDE.md` | `f96c98bc180acef54d1a22e0ddf2ed04aab48e70` | Historical only. Retain at the source revision. |
| `README.md` | `aa5f152f4c65db5f4bc2dfd253bc859d3780a8a9` | Historical only. Retain at the source revision. |
| `benchmarks/workload-v1.json` | `9d8157f0b06f457ca229c6f50ce5399667ac02bc` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `corpus/manifests/ckan-20261126-local-v0.json` | `24b633dd44e31b296d925a45cb105ad0f8d32ad5` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `corpus/manifests/v0.json` | `e9e8afdf62a470354c207cc387cfeaeacf6ab7f8` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `corpus/manifests/v1.json` | `f2cc82623c0055fefcfe446e507f3ffc05f19bb2` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `db/migrations/001_initial.sql` | `736f4d2301f0dc7d2ac2abb8e1551e4f7cf14257` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `db/migrations/002_cdke_state.sql` | `b3dd417e088679a4c1c14a7e63163675e0a7b37e` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `docs/DEI-2-story-train.md` | `847d156dcd80a9b1c25666cf4e93e142145a37be` | Historical only. Retain at the source revision. |
| `docs/adr/local-cdke.md` | `978c27d5a9168934ff581eb73878164703e04e43` | Historical only. Retain at the source revision. |
| `docs/architecture/local-cdke.md` | `1ab077372ccadbff66d7919741295f421f2b6c97` | Historical only. Retain at the source revision. |
| `docs/contracts/cdke-api.md` | `f7a1f4ea28d0fb178f47c56988a0db1b35567ed4` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `docs/contracts/inference-api.md` | `aa54172a140475e81ebcd8ffe22aa2044745e414` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `docs/data/ckan-source-inventory.md` | `272d2d29593e0b9f87336f2db485b6c39e50a30a` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `docs/data/corpus-versions.md` | `36a7d1b019c43d1dc037a3237ff4c3eee064f95c` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `docs/evaluation/judge-protocol-codex-v2.md` | `f54c5e19ac7ae46d05f9858a36705c0da942eebc` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `docs/evaluation/rubric.md` | `06594a5c6434c371b557e4007b0dc0e445537584` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `docs/operations/local-capacity.md` | `11c48bf39392d262000d4517ad0d079ad56893e4` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `docs/operations/local-ci-and-rollback.md` | `59ce9c7e82ca4f46c42f81ce21396334fe2e89f8` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `docs/operations/local-resources.md` | `1b173f671815b08699ba8189d01c242a1c5caadf` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `docs/operations/local-stack.md` | `2d5e526958ddd18ed08a1ef8e5999ffb97a73271` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `docs/operations/model-artifacts.md` | `45856f2ee818b0b31553c62e5442bd0637266a3f` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `docs/sdd/changes/DEI-10/SPEC.md` | `3e45b67b0e71de36783ee86791c6875ed7389d90` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-11/SPEC.md` | `dbd9e9a93685cd57e5288be9924c2a96a1a39d95` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-12/SPEC.md` | `2c4b46ded2c22840b73d2308abb0b508a7357c3f` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-13/SPEC.md` | `a1a45c5826617d9571ca51a40139af7f2f49dce2` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-14/SPEC.md` | `9f21b65143443bb6cee1962eda64989bf3ec7eeb` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-15/SPEC.md` | `84f7c7ec0f6c389c9e2f6d07746e0f1a8aaa9a2a` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/CHANGELOG.md` | `2a5b20166d11d2107faaa59d136df923152fb5b7` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-10-backup-restore.json` | `164b2d36ed5405c70cc5a561c09ea9fa48996f89` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-10-gpu-probe.json` | `cc1490299d6b4d687a10730b7bb981339336125e` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-10-secret-probe.json` | `6ef7c606fac2befa935ae199e49470099fa35500` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-10-stack-probe.json` | `207462e28623f9282ff19f724d5563a911e4215b` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-11-admission-probe.json` | `e3b2c99db3261fd4f87f6877399d4fe654ae3a8f` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-11-api-admission.json` | `b2a39e3e4e812a34b6887bb5a9bbe5c1f196bbb5` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-12-alert-clear.json` | `463f7871eaf30068af2b51c381dc8294b30473bb` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-12-live-observability.json` | `0d5b109c691cbd6c6a01725ef614a57154524706` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-12-one-abstention.json` | `4f37074bb69202bad14db134840615bd424f5341` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-12-one-observability.json` | `ae20b16a1ee9d43cf3f1aab3795130f86bc1654d` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-12-traffic-rest.json` | `79c173c4816e8def7da40bea5957f15ec9c91e63` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-13-candidate-smoke.json` | `c7d9d00fea4b104bb69f2729301423fce4f7dcf7` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-13-hosted-ci.json` | `53178f4285f7f355c70dc9ae5563aba67ab86e39` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-13-local-gate.json` | `063399872902187be052054dc4512497899b2013` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-13-package-rollback.json` | `afe3bbe53134ed5683df37b0f10596d603aa9f0f` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-13-rollback-smoke.json` | `e0701d431595cbdb5c0cc144db61ebace3a8909c` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-13-wsl-candidate-smoke.json` | `7b82a53b0ddaaf30da8f8cbf99757460068dc1e1` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-13-wsl-failure-probe.json` | `c6e10a50ff7550da6b4df16a2f3be3e6e26b450a` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-13-wsl-package-rollback.json` | `0dac9077f730a3ca92e886792d19741eed2ab6c8` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-13-wsl-rollback-after-candidate-failure-smoke.json` | `4906cde4b0c62476f72a93619abd027675f68378` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-13-wsl-rollback-smoke.json` | `115998101bfa780f4b759119cdf615e12a4573e3` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-4-host-probe.json` | `a13286a6523e34fed7af2bb27e3085e7a8730878` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-4-transport-spike.json` | `530d3416d423e1eb84dc0128b9eaf6b5dcdad0ac` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-capacity-probe.json` | `f56a86c8c2242d8720a821a27d41163b17192595` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-e5-cpu-probe.json` | `6392901cb8702234aa07100a5765d991e33c9cf8` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-e5-cuda-probe.json` | `802387ac79135b64c1ccd299170eae56b97d52f1` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-gemma-gptq-final-direct-benchmark.json` | `9ac0b054978a43c6e9c463b6a7ff8062692a9f7a` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-gemma-gptq-final-direct-vs-gateway.json` | `786cd8e95c6ebfd558deb61a8926414e45107b9c` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-gemma-gptq-final-gateway-benchmark.json` | `81d85c7e4d8c13cce78b817f737b9fc21fe14dca` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-gemma-gptq-final-pre-body-limit-direct-vs-gateway.json` | `338541fd53f893c7f5dc13949932999b00f6b85e` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-gemma-gptq-final-pre-body-limit-gateway-benchmark.json` | `9ef6b2718ed84b9efc3049042cf9db3bd68b12bb` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-gemma-gptq-final-runtime.json` | `40e9c9380a7227ecac961ee559920a85293a26df` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-gemma-gptq-final-vram.csv` | `b50c11178395c3f87a18d10895ff4b77a6a68a4d` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-gemma-torchao-aborted-vram.csv` | `f7d55e9b2484516f9cb9b652fe44fcdbe058b2ec` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-gemma-torchao-invalid.json` | `1da29ea100c4262e5a4409b96eb5e03d29448fd5` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-gemma-torchao-preflight.json` | `7ccb38f3871c18ca86eaf045ed04b229b25c3353` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-outage-probe.json` | `69dc48505e461df4e0ab12fa7e3ae41ef1e1946e` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-qwen-direct-benchmark-r2.json` | `faf6c20ff6e16fea49e3c46a2eebedc8027f3121` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-qwen-direct-benchmark.json` | `1b0322ab7e1fbc4b924c9ce14c342b7eaba7e653` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-qwen-final-direct-benchmark.json` | `883a91ea54ef63edeae810ce0ccb28e0aa1d4f81` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-qwen-final-direct-vs-gateway.json` | `85be5ed7ae2c3b1845f740b653fdaaad12e6e26a` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-qwen-final-gateway-benchmark.json` | `99643451404e4e16ce86f492808a5aec3181c3b1` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-qwen-final-pre-body-limit-direct-vs-gateway.json` | `b5f865331c8a33c026d15dbc93eb024fd2317427` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-qwen-final-pre-body-limit-gateway-benchmark.json` | `386306476e1cefa1a809c26e73542e71702abc48` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-qwen-final-runtime.json` | `46c24bf0cc402e5811df5a52c22a1f7ac0ab61cf` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-qwen-final-vram.csv` | `35399d3637cc0010edcabb92a985127e694c63fd` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-qwen-vram-idle.csv` | `aab65e71e3c024a80dfec50332cda2f93f72a6d5` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-qwen-vram.csv` | `838836b7abfb0bc8fbe52153f80b13df57561591` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-recovery-probe.json` | `72deab9e74484fadc24bd9364c88a5c90142f39a` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-5-runtime-probe.json` | `07a5a683797f8d698807a23cb5c97d18ac029d82` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-6-api-probe-pre-output-normalization.json` | `ea9dd381b60ce7f1da60dd20aed699a38be9a563` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-6-api-probe-pre-prompt-tune.json` | `25b8a5b15b5dfde519668fa4b6031badee15ab48` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-6-api-probe-pre-ready.json` | `d665a8a7a59d5d198d8923d61d26fe41d6a3e865` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-6-api-probe.json` | `4cd7c4900f81909242e1159cc062a6f60a5448f2` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-6-enrichment-probe.json` | `ea837192b4a93a68df7817ffc746af612d6af166` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-6-enrichment-repeat.json` | `5b56a19d88289b2fa97fc4da58dcaef92aba7ae7` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-6-evaluation-mode.json` | `113c397cea8f2e86a4b9893857145e582a4cbbf2` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-6-gateway-outage.json` | `f5cab708d8b40455f9460878e92eddf109c8d4c4` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-6-outage-db-readback.json` | `e80e3ce07348feab084bc68925c79d8fc5398d0a` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-7-gap-enrichment.json` | `f1ce873013c07a73e32391678e353c4db34c16c0` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-7-v0-postgres.json` | `331e7537338127b1dbb6bc77b23367441d53845c` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-7-v1-postgres.json` | `a1368971c8cf38ccf7dfe61f44940a7581c90456` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-8-hybrid-probe.json` | `4f907d936b1fa03ba391fccec944cdcd71efc1a4` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-8-sufficiency-pilot.json` | `81febc18ea8e013be137d158ac8045510e5793b2` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/DEI-8-vector-index.json` | `4d53626f220b576de4c6c1e80c152cc0f5e9dbb6` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/PLAN.md` | `ef0e547a8ed4d474ced37be61d9bde5abedefdf8` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/QA.md` | `1e4ced771875c1dd6246e3bbd5623a0f35e38eb0` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/REVIEW.md` | `ddf3fb7108f6be5b53ccfa80222df2717d848650` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/SELF-REVIEW.md` | `499bcb7f35cc9291b1f5affbf8d51a09c5c805b1` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-2/STATUS.md` | `d7171d04e6c714fd2673a9f148124d51574e4e26` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-3/SPEC.md` | `a118f0117ac68e69e8c15722fac625690c036843` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-4/SPEC.md` | `d4810f51c796d466a3013ea71a35d38bf087cd6f` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-5/SPEC.md` | `2ba8d4b7a9ba17b6f5fa317822dfa7149be6db81` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-6/SPEC.md` | `653510eb6555dfbcd410f55deff744e39790d8ad` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-7/SPEC.md` | `9dba1b52b24f9419399f2d719a9c099188f9c5d6` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-8/SPEC.md` | `e5ea75dff913b57d0b43c1b263ec0ee05044eef8` | Historical only. Retain at the source revision. |
| `docs/sdd/changes/DEI-9/SPEC.md` | `5e4102db5aeb2416ef132080aadf4bdac1c2a661` | Historical only. Retain at the source revision. |
| `evaluation/datasets/build_dei36.py` | `1054529c72a861c3cc19a4327b45d1a0a66d83c9` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `evaluation/datasets/catalog.json` | `1d24bd598f3d2261990e589722ab6fb2bfabacd2` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `evaluation/datasets/development.json` | `f93d99858ae08ec228daec95a9fcb41fad7e4644` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `evaluation/datasets/final.json` | `f1a2fc06b20ef09df229c2a6280747f1e57e44dc` | Preserve as historical evidence or sealed input. Transfer requires separate review. |
| `evaluation/datasets/seal.json` | `72aa6e171bead9566789ce89c2a5584fd51c61e8` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `evaluation/datasets/sources.json` | `82ac7ab0a793f0a8becf4b1ad85d5ff4803c5334` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `evaluation/datasets/test_build_dei36.py` | `7a5e9c7b2518e0a5fa8d6ae22c255f496d6f19fe` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `evaluation/sufficiency-policy.json` | `3f98136228ec983eda8ebdea2d5cc934a026c1d7` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `loadtest/compose.yaml` | `8e6ad21eeeba85f333551ec574b2370651455a89` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `loadtest/local-k6.js` | `a6df2059e9cedabaaf3e7f321d49c1e11252d754` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `loadtest/matrix.json` | `3d3392d722a1e61b23d909f05ea805b2e98ba5d5` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `loadtest/nginx.conf` | `b025102b9296c7d251398da4d0cc853336c72132` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `loadtest/results/20261126-231951-gpu.csv` | `770393d2f7f69fbf770b8e8c221b91e44eb4d652` | Preserve as historical evidence or sealed input. Transfer requires separate review. |
| `loadtest/results/20261126-232053-gpu.csv` | `fc6bff82cdf2750fd43a6fc8003765cb6849af0e` | Preserve as historical evidence or sealed input. Transfer requires separate review. |
| `loadtest/results/20261126-232116-gpu.csv` | `5634a605a12ddd726545bf6c7f1aebd2b6566274` | Preserve as historical evidence or sealed input. Transfer requires separate review. |
| `loadtest/results/20261126-232124-execution.json` | `a3e39a85d4be6bb027d974c77db48b2d435341bb` | Preserve as historical evidence or sealed input. Transfer requires separate review. |
| `loadtest/results/20261126-232124-r1-c1-warmup-k6.log` | `460f90548da30ded35b09fc813558a2c3defb425` | Preserve as historical evidence or sealed input. Transfer requires separate review. |
| `loadtest/results/20261126-232124-r1-c1-warmup-metrics.jsonl` | `6a36932e2078e619724dec8dff354f5875a96c47` | Preserve as historical evidence or sealed input. Transfer requires separate review. |
| `loadtest/results/20261126-232124-r1-c1-warmup-summary.json` | `8b8f6f544aa98d95d7905e7b401d987336157c1e` | Preserve as historical evidence or sealed input. Transfer requires separate review. |
| `loadtest/results/20261126-232817-gpu.csv` | `eb9a0ae09d8517beb30cd81d691cda0a2b5d4bb4` | Preserve as historical evidence or sealed input. Transfer requires separate review. |
| `loadtest/sample_metrics.py` | `c678ced99205f99f0658197a38939444004e8ecc` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `models/embedding-manifest.yaml` | `b3f487a402c81265db3df240a8036398f361e404` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `models/manifest.yaml` | `b6a27f16839c6e5fc31e0479abdaea20bdc984ba` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `ops/api/Dockerfile` | `97de600c130dd4985e72f54d1a7260b201aed09e` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `ops/ci/Dockerfile` | `7f7e23f8cf7110944fe474f82877ebb97a86bb6c` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `ops/ci/requirements.txt` | `855ce87201c8d9605977ae5dcb952c464946c0eb` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `ops/compose/compose.yaml` | `623fb1ebcfd2afd80e452b6b2c761aabbf3986a7` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `ops/corpus/Dockerfile` | `8c0b9b60300e2c672597efd6898cd93b01c328f5` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `ops/gateway/Dockerfile` | `cbd16352e1f83a28540d74acb5d23ebfe8b74b31` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `ops/observability/alerts.test.yaml` | `31a49b1036bb1608ed9f35e0e51f134275a4d5d1` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `ops/observability/alerts.yaml` | `cfb9d0165488125080105d917324cded84f739bc` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `ops/observability/alloy.alloy` | `2bbcc26a3f7e7f3170b535d3230a26e32b4e32e9` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `ops/observability/grafana/cdke-local.json` | `a4ca5d736e6f34e7776ca19c387835ee2d7ac938` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `ops/observability/grafana/dashboards.yaml` | `e1c3e957d1a8ffffe42285b3597401818b8aecd1` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `ops/observability/grafana/datasources.yaml` | `1abc23ee5cf9337600150101042851f0af40debf` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `ops/observability/loki.yaml` | `0b993de0ad06ce1b730efdeacd22646294675527` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `ops/observability/prometheus.yml` | `3b46a23f7bc3cdb11de8e90d6626e55db68687f3` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `ops/proxy/nginx.conf` | `cc6e949b35b4b65dd0ed15d11a56842a4c855839` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `ops/retrieval/Dockerfile` | `36e7391f081a7f583f060cd77f175f76963fc552` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `ops/runtime-lock.yaml` | `47f522459bc5b95eb7693453b7a63f8d221873b2` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `ops/runtime/Dockerfile.vllm` | `a1850394e882b95b5636a544b20f0175daa3b218` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `ops/runtime/torchao-requirements.txt` | `93497f52fb232d62b4b06aff295abceb75609499` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `prompts/answer-v1.txt` | `f7fc9f4e3854012cbcfc71d73dfd97073a8d783d` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `scripts/benchmark_vllm.py` | `647bfc48fd2d901c422d92ffa9ff820afaa2d279` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `scripts/build_ckan_snapshot.py` | `a03cc67b0d07c8c1de58c302c6b9aed18fc7ffb3` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `scripts/ci/smoke.py` | `dae75442152beded706ae6e387dcce6401f3270b` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `scripts/fetch_models.py` | `dd707fb9dcbb8a17a6abde01315578c5dcc3f4f1` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `scripts/load_corpus_postgres.py` | `b22912b04a4c127edc42216ba1f49a0b7a3d1293` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `scripts/local-checks/dei-11-admission-probe.py` | `c236696fe8842d96d9e71d799bb18e163d44c87f` | Gateway probe reference. Adapt only the isolated checks named by the PLAN. |
| `scripts/local-checks/dei-11-runtime-stub.py` | `3102f4f16019627d7a6ebd31dd4fa97fa2109a31` | Gateway probe reference. Adapt only the isolated checks named by the PLAN. |
| `scripts/local-checks/dei-12-inspect.py` | `b587db9962834334dd222146ebf24b399564c6c5` | Historical only. Retain at the source revision. |
| `scripts/local-checks/dei-12-traffic.py` | `bdb968f910b2922b3d30707f38d395344eace774` | Historical only. Retain at the source revision. |
| `scripts/local-checks/dei-13-package-smoke.py` | `e893a66cc66067b8507fe88d331f5199d2765e4a` | Gateway probe reference. Adapt only the isolated checks named by the PLAN. |
| `scripts/local-checks/dei-13-rollback-wsl.sh` | `92aaa89c3ecbba08e9e27b3c50c77b26e719ec20` | Gateway probe reference. Adapt only the isolated checks named by the PLAN. |
| `scripts/local-checks/dei-13-rollback.ps1` | `a943a617ce29d51a29e46b8811720823d5a9e65c` | Gateway probe reference. Adapt only the isolated checks named by the PLAN. |
| `scripts/local-checks/dei-14-ac-02.ps1` | `c4d08380e0e877d0356533fa3ff87bbc4e2b1c27` | Historical only. Retain at the source revision. |
| `scripts/local-checks/dei-14-ac-02.sh` | `c636e434fc06628e56679a767183694597916eab` | Historical only. Retain at the source revision. |
| `scripts/local-checks/dei-5-ac-03.sh` | `4ef5ddb8a5c2a2c96dde531bbf583e8de2840a95` | Gateway probe reference. Adapt only the isolated checks named by the PLAN. |
| `scripts/local-checks/dei-5-ac-05-client.py` | `47986fc9bd8a4e23465eefb459af7551f923ea6f` | Gateway probe reference. Adapt only the isolated checks named by the PLAN. |
| `scripts/local-checks/dei-5-ac-06.ps1` | `d7eeaa721d5d4e9ee428cb4a2b147fae42cdfb3f` | Gateway probe reference. Adapt only the isolated checks named by the PLAN. |
| `scripts/local-checks/dei-5-ac-06.sh` | `8c79ab5a4d4d1a3bc3e7218e83fa19f85c3b48d7` | Gateway probe reference. Adapt only the isolated checks named by the PLAN. |
| `scripts/local-checks/dei-5-e5-cpu.py` | `e79893070da5e854b430f3335ee4aa9765031a00` | Historical only. Retain at the source revision. |
| `scripts/local-checks/dei-6-api-probe.py` | `879239baa0270fb2eb1ebd3e1a933e00f6936b2a` | Historical only. Retain at the source revision. |
| `scripts/local-checks/dei-6-enrichment-probe.py` | `67e352af1c36f4d55c21d198f8f9083698d9c1e7` | Historical only. Retain at the source revision. |
| `scripts/local-checks/dei-6-eval-outage-probe.py` | `a5475811a38cf7d4f6af136cfe9c56b2962d9e4d` | Historical only. Retain at the source revision. |
| `scripts/local-checks/dei-7-ac-03.py` | `075f0c080c1ef4da4151a590576eb1a205fdfaf7` | Historical only. Retain at the source revision. |
| `scripts/local-checks/dei-8-calibrate-sufficiency.py` | `1ba86ea3748a94b8aeb6953f04ddf4cad5657abf` | Historical only. Retain at the source revision. |
| `scripts/local-checks/dei-8-hybrid-probe.py` | `eadd487262135a1d8c36d2c651e47534929ba57c` | Historical only. Retain at the source revision. |
| `scripts/local-checks/dei-8-index-embeddings.py` | `6be4ebef4e2497cbc30d9282dfa47e5cd396a65a` | Historical only. Retain at the source revision. |
| `scripts/local-checks/dei10_backup_restore.py` | `90f593cd0531ff4d27a83b523450bc5dc0944420` | Historical only. Retain at the source revision. |
| `scripts/local-checks/dei10_gpu_probe.py` | `e662998193e94f5dca5ef75f691041f1d5907aa7` | Gateway probe reference. Adapt only the isolated checks named by the PLAN. |
| `scripts/local-checks/dei10_stack_probe.py` | `68de7ed070a6e0e0991b9b2ba25c318f4ed5a81a` | Historical only. Retain at the source revision. |
| `scripts/local-checks/dei4-compose.yaml` | `5ff5daf6efb438721376e114bcbea1bb05b02955` | Gateway probe reference. Adapt only the isolated checks named by the PLAN. |
| `scripts/local-checks/dei4_spike.py` | `03d6f99082c3fcdc043840b9f6cbbc3a6eedfa19` | Gateway probe reference. Adapt only the isolated checks named by the PLAN. |
| `scripts/local-checks/dei4_stub.py` | `07ee1cb0414119eab8ac099d6b4005fd1e22de16` | Gateway probe reference. Adapt only the isolated checks named by the PLAN. |
| `scripts/local-checks/probe-host.sh` | `2aa617d66d92d1949e346e384eb5e6831ddbfdc9` | Gateway probe reference. Adapt only the isolated checks named by the PLAN. |
| `scripts/local-checks/probe_host.py` | `da338e3bc9532c8b9b0f8b339e4621347d339b74` | Gateway probe reference. Adapt only the isolated checks named by the PLAN. |
| `scripts/materialize_corpus.py` | `9d899c181a5260cb36d163e1a7c90d82821f480a` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/.dockerignore` | `7c3a8d38c3d2baa902eb7f442a392ce25b77a16d` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `src/cdke/__init__.py` | `b7ed2ef74a1444cd34b9d44a37c6547e41b35d43` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `src/cdke/api/__init__.py` | `21e397679f826a79444334ee52e53b31306f481d` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/api/main.py` | `bd6cc04c77fa6bd9531b34eaadb52e8d111bb93b` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/api/server.py` | `1fab2eeeab5a7a1af9815c39a338aab897f4c123` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/corpus/__init__.py` | `46ba52f4d3890f248ac6381281fe0dc35aa8323b` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/corpus/ckan.py` | `e4bfdf5e183e8efbe1a3824951812d23c732e0db` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/corpus/delta.py` | `716da1e62cf114bf89c227867acc8ee6b0f6a274` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/corpus/enrichment.py` | `324ef7af84e6c16e33ef1f9e2f1b2910af644701` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/corpus/gaps.py` | `3b7877444c544a8a4965407edbe95bd502a290e9` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/corpus/index.py` | `50767f3833d6502f6977b8467c418031f109e2c9` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/corpus/materialize.py` | `8c7bf32cd10c4d6f289e42d405becc6877019dea` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/corpus/postgres.py` | `c04eb9ae760d6f6fbdf2eb99e982b51f0b62f803` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/corpus/snapshot.py` | `489bf64d185409f32baafb1d2c0b907f642ce5c1` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/gateway/__init__.py` | `49f40c8b1820de0a4ceb4f083e8276af4a4d003f` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/gateway/client.py` | `d773010b1b5c74a3b9a5c94ff356999253eaf9dd` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/inference/__init__.py` | `4dcbf02e20a68815625e060068ea445ca9efead4` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `src/cdke/inference/api.py` | `ccf52bd44143d520cba82d54742d1833748de714` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `src/cdke/inference/embeddings.py` | `6068e35ecb1573ee924ccf7569087c8e1b8215f2` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/inference/queue.py` | `6b2538b1f5ee4f4ccba5b4157f4835ee1f35f3a4` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `src/cdke/inference/runtime.py` | `f9dda4e920bb055d234b81cb24edb211686cc131` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `src/cdke/inference/server.py` | `6143db8283bb3529618e12fa13e4bfa2c601b2ad` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `src/cdke/orchestration/__init__.py` | `81e58983594297b68509c0b632eca7815d0a0d3e` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/orchestration/flow.py` | `8d8ff9019fe62d8ec27892aea7d119ab0adfcb21` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/orchestration/source.py` | `b89208dd0816c141fc1da8d0a1afddd2b7084af2` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/retrieval/__init__.py` | `a6d1e3685529a19049d145faa5918216052e3a5f` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/retrieval/citations.py` | `186323123f795aa4caf4723515c1bb50e96601c9` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/retrieval/embeddings.py` | `2c5cc4ddee4d8cf783410e81b3c98b34601823ea` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/retrieval/hybrid.py` | `7ce83d98982de92dedb8e414900f4cbbc68a81fe` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/retrieval/sufficiency.py` | `1b8c3a9c81249cf715036baf62d975a1940c8866` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `src/cdke/telemetry.py` | `7c80ac21d3c58c3a44d9cf2229e22cdffb444dff` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `tests/api/test_predict.py` | `e8524b44a42b6cede858ad4947340b06e03ac1d5` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `tests/contracts/test_embedding_api.py` | `3f0325fa92e69c4932874c0f026283b6f11e0210` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `tests/contracts/test_gateway_server.py` | `3a89eeadc2b0c517841c22f7b28e6b1fd4d5a47a` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `tests/contracts/test_inference_api.py` | `9e9166f3b6664732b95835ddc285d579d690a52a` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `tests/hardware/test_gateway_models.py` | `1e148c7c1c9f0d3128e5c16e172d1d0262c43a00` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `tests/hardware/test_gpu_models.py` | `da53005f019c3a24db80c2a9743dd5c6d79347ef` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `tests/integration/test_backend_failure.py` | `5346be03bd77972fd3b5b40b877d2ee604b05396` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `tests/integration/test_enrichment.py` | `99c02510c8fb97ad6be53e97112b86bcb2865a48` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `tests/integration/test_gap_vector_index.py` | `6dbc5b567d774aa5c5eafaf8a420284bb9eb99ed` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `tests/integration/test_gateway_queue.py` | `93e191e8f8a90488eff4c4199f448ed3193d35f6` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `tests/integration/test_hybrid_retrieval.py` | `33b2f9c115977c0df2ecd17c84f8b660da02a423` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `tests/integration/test_persistence.py` | `4f017cd0819a5ad0dc1ce416071d0cce10b3cf79` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `tests/integration/test_transport.py` | `f88e30ebd438e555631063d956fd02ab2ebcec8f` | Historical only. Retain at the source revision. |
| `tests/loadtest/test_local_matrix.py` | `6d7cf8dd5bc1d9574c29c09f6df9693266c88da8` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `tests/local/test_benchmark_vllm.py` | `1e232940ed12ca58c60365080798dd60d2c93591` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `tests/local/test_gpu_probe.py` | `d7f35e76cc84a92d1e7c84fdc6010b239c46513a` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `tests/local/test_host_probe.py` | `2f5f972d0ccd6064335874e747d935b8f5faaeae` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `tests/local/test_model_fetch.py` | `26f43718df89cc11e6d4d62241c04452c31f050c` | Gateway candidate at the corresponding path or its reviewed PLAN target |
| `tests/unit/test_cdke_flow.py` | `989d42676201200a71b937fd8043efd6a183a056` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `tests/unit/test_citations.py` | `f5a66c6d983fc5257c782d8b6fba18d3d1c86ddf` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `tests/unit/test_corpus.py` | `33903e23702fa2ac0980dcc61aab4f1db09f23b3` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `tests/unit/test_corpus_index.py` | `f25eecd3c479fa0ac71c23ed0e9cf17be48229f3` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `tests/unit/test_corpus_materialize.py` | `81bec49f401d9aacde455ac8ae0c2b26c53929fd` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `tests/unit/test_corpus_snapshot.py` | `c69f46c9bb9e20d744a7b8244a4e3373ede84487` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `tests/unit/test_postgres_index_loader.py` | `b9bd26bdb70f683d7b310d6e2828929c5f7d031c` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `tests/unit/test_retrieval_embeddings.py` | `274f50eb26f6fda790fe820bef563932db367904` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `tests/unit/test_source_lookup.py` | `e938d3161c5c35aac2facc400586e8d360fe7eb8` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `tests/unit/test_sufficiency.py` | `e7f2059a844eefc7f257d0237dbe27b12c8c3ca8` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
| `tests/unit/test_telemetry.py` | `e987183fb02e700f31183771bed52ce0a49023b4` | UNLu cloud candidate. Determine the target in the cloud SPEC. |
