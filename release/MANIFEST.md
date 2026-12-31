# MANIFEST

Every file published in this repository, with its SHA-256 **as published here**. Nothing
else: no private path, no internal document, no staging artefact. This file is the only
exclusion, since it cannot carry its own digest.

**The digests below are the ones a reader can check.** Where a published evidence artefact
was redacted before release — an absolute path, a hostname, one local export path — its
digest differs from the private archive's, and the digest recorded here is the
post-redaction one. `docs/REPRODUCIBILITY_ARTIFACTS.md` section 5 lists every redaction and
what it touched; each is metadata-only and changes no measured value.

Two digests in this repository deliberately do **not** agree, and that is explained rather
than reconciled: the `effective_code_state.per_file_sha256` block inside each published run
record is the digest of the source **as it executed**, before the CeCILL-C notices of
`release/NOTICE.md` section 1 were restored. Those restorations are comment-only, so the
behaviour each record describes is unchanged. See `docs/REPRODUCIBILITY_ARTIFACTS.md`
section 5.

Verify the whole tree from the repository root:

```bash
sed -nE 's/^\| `([^`]+)` \| `([0-9a-f]{64})`.*/\2  \1/p' release/MANIFEST.md > /tmp/hand.sha256
sha256sum -c /tmp/hand.sha256
```

**229 files, 11,618,830 bytes.** Generated 2026-10-02. Regenerate with this script after any change to the tree.


## Root — project metadata, environment, licence

| File | SHA-256 | Bytes |
|---|---|---:|
| `.gitignore` | `535767271e906e51a9bd2d6bb5b7cf95e4a7bf75704fcfba332cb4e49f569e10` | 5,105 |
| `CITATION.cff` | `d26289dc6834ab7fb893254956fef92ca3a32c823b4dccd9162dee24eaf6ccea` | 3,149 |
| `LICENSE` | `04a0056cb7d15f3c3824ac1901f1c678d2e98b02721ab80f2d7dd4e93de20702` | 1,072 |
| `README.md` | `f33c754a9ad5fb6a6fab638fca4fd4d0ffe2a1d7085ac3415340c186589718ea` | 18,512 |
| `dataset_audit.json` | `2581dc1b6ce607973071edfc554ba1b359be8e27e9c49619fe2a20d877ecbf7d` | 49,093 |
| `environment.yml` | `3ad9240a921c022c70d124320a772c8475a15c1772411a72e61cb168186c3017` | 1,328 |
| `requirements-pinned.txt` | `ca57b6cd97efd9137c1510e4e875cd75d683a63433b8ec997fc043ed15ae930f` | 1,351 |
| `requirements.txt` | `b20bd88243ed85937e3e42f64a6a56c05dc5ad9fc78c1f1d877f5f7cae42d57a` | 1,133 |
| `setup.py` | `a087199980324ff71c45bd71ff84d1fe044a51322c8cb1aeab0b5ef5cf86a2f2` | 1,466 |

## Paper — the manuscript, the supplementary, and their sources

| File | SHA-256 | Bytes |
|---|---|---:|
| `paper/README.md` | `447137c4f4b4a0c1fec11bc1a72dc586e9e3bd4b78b0c92cace89f8116e9e338` | 3,753 |
| `paper/manuscript.pdf` | `f15680d5624d831c8a44a8bb8c920b0c87585bcf960d10093bc66ea65d4e6699` | 2,834,942 |
| `paper/source/figures/hand_architecture.tex` | `4e8cdcc127e1ea22bcfda74e1f977d20f044359e33352971b47b71196cd771f2` | 13,367 |
| `paper/source/manuscript.tex` | `b47fea33b2b2c7ad518d9532a59c1d1dbc58209bdaaade9f094213085243b9aa` | 78,379 |
| `paper/source/references.bib` | `b8adca16ee16b048ed2b20e2adcfe0605f9bc2f05d3035182b12fa974daafbde` | 48,536 |
| `paper/source/supplementary.tex` | `1667f344cb7beb36ef1ea4ec49950f60c9b8f2ba761668ecde9c116dcc5de8f1` | 41,894 |
| `paper/supplementary.pdf` | `7a614448e9ffcc43bd42a78a62e7fdc6a0b54e4f9a76259107069d0927f6f117` | 3,582,238 |

## Documentation

| File | SHA-256 | Bytes |
|---|---|---:|
| `docs/REPRODUCIBILITY_ARTIFACTS.md` | `abce0927d140386f90093469c998399d84198d4e0e8f1de130a6454f9f84d10f` | 19,455 |
| `docs/ablations.md` | `51fbdc708bb0d6e724f4e9e62a60e46236c34f79c6017db4afdeaac603da740c` | 13,715 |
| `docs/changelog.md` | `c3d4e915a963dd4eafc0d7cb5fb421d63ce2cc1f9cb43f9f721b0097dd007034` | 10,501 |
| `docs/model_card.md` | `eb8ff45c39a836791146f04028d4256848632f2440d60d6e6abd610c71dafd33` | 8,265 |
| `docs/reproducibility.md` | `266553617c922f91d38b148fda3343fda61d5584fd5a0cd0f99feaf71ea66c94` | 42,841 |

## Library — hand/

| File | SHA-256 | Bytes |
|---|---|---:|
| `hand/Datasets/__init__.py` | `0feeb664b42b08e4ec6cfcdf7af2006243a4403b66c7581c0926bff2e293457b` | 1,810 |
| `hand/Datasets/dataset_formatters/__init__.py` | `0feeb664b42b08e4ec6cfcdf7af2006243a4403b66c7581c0926bff2e293457b` | 1,810 |
| `hand/Datasets/dataset_formatters/ahawp_formatter.py` | `6c760fac75eeafa9aeae106cdfa77a684a4ecc1fcf29a03fd2135f16f2daa3e0` | 18,271 |
| `hand/Datasets/dataset_formatters/bentham_formatter.py` | `50332968b1d7fc569b2a5e559953c1070fdd42ca8f3dbfe9fc3e2a517078eb61` | 16,034 |
| `hand/Datasets/dataset_formatters/generic_dataset_formatter.py` | `1dc5d1472ec1302cb8e4def83fa4010629d7c7682f243980ac7bb203f2315f1e` | 7,329 |
| `hand/Datasets/dataset_formatters/iam_aachen_formatter.py` | `765f4bd0c09a3d634bbd55ad4137f99f352ade4b77a9c0262c5dce6a1ce39338` | 16,573 |
| `hand/Datasets/dataset_formatters/iam_formatter.py` | `545c1bf7b49df5007a355fba50c19c5c1dd0cca5065246eb9afa60682e072471` | 31,280 |
| `hand/Datasets/dataset_formatters/iam_histdb_formatter.py` | `e18d5bee3505ebf3e28d8b8ad5cd791adfbcd556f06e1ab908355f5c9a505eb4` | 16,157 |
| `hand/Datasets/dataset_formatters/khatt_formatter.py` | `68124b0a19c10b214c38d99eef4bfbe8897fa2dcbf77679f0213e457a947456e` | 16,135 |
| `hand/Datasets/dataset_formatters/maurdor_formatter.py` | `7e8cce7180c72718510e5373f6323a4267a46fa79997595ec110773d20faa135` | 30,728 |
| `hand/Datasets/dataset_formatters/read2016_formatter.py` | `90bb01cb30b5bcaa522943e86815d516ff4dab66fc3cfee36f767fb8cfa5573c` | 39,600 |
| `hand/Datasets/dataset_formatters/rimes_formatter.py` | `33ba08410132df0c6c39d92a2c0082a53344939e3005b8fdef6f428a475ee514` | 18,008 |
| `hand/Datasets/dataset_formatters/utils_dataset.py` | `92f5e582cd84960b57e8518d398d5242d5fefc935ba7399e65e78bcc8701fd9b` | 2,307 |
| `hand/OCR/__init__.py` | `1fb420fb97268c8de8d7833844b357cf68c6b72ccc24c1347793b774f71b123f` | 18 |
| `hand/OCR/document_OCR/__init__.py` | `225e50f404dd5fcc97a95c6d3ff9d8a94844c73c4f0bfaa4fd65d0ff88747b18` | 16 |
| `hand/OCR/document_OCR/hand/__init__.py` | `a0b2905e90214235d2b456240fff2556a90944254307c4f2c0effe103a21b097` | 17 |
| `hand/OCR/document_OCR/hand/main_hand.py` | `d0186cc6268d6761d423300981c3ba64a5c583a4a28adaebb33c50d482e3d320` | 13,312 |
| `hand/OCR/document_OCR/hand/main_std_hand.py` | `162cdf9b0228c8cde900a073bcf079a1e250b93a21b3e01cf4b3f9686a6742dd` | 10,491 |
| `hand/OCR/document_OCR/hand/metrics.py` | `196c75b049d390bbfcaf3352428f39df61b01e9a98755df5b68fab57c1064e77` | 7,228 |
| `hand/OCR/document_OCR/hand/run_debug_training.sh` | `7f88efa40afe5e6dc556127a2285742862949d142d296e3e869be435c3b03e45` | 746 |
| `hand/OCR/document_OCR/hand/run_multigpu_training.sh` | `6988813a14f81e05053be24059d83e68bb052705cdd9dbdd052bbac1dd27d7ae` | 1,071 |
| `hand/OCR/document_OCR/hand/run_training.sh` | `cc31ac4dd8966ae78e35f850b2575bc77fc67175b9a46c9f1762be6575b7cd23` | 1,052 |
| `hand/OCR/document_OCR/hand/trainer_hand.py` | `d2b7a51b903ad24ba3db67738bae2a6c1b694e3c1a292721056f5e8f6cb6b083` | 8,611 |
| `hand/OCR/document_OCR/hand/trainer_std_hand.py` | `6fe1ecbb99782cc0cac9b9e6665533172cc4b44fefdc7162e4b9b8ee11644f2a` | 29,104 |
| `hand/OCR/line_OCR/__init__.py` | `225e50f404dd5fcc97a95c6d3ff9d8a94844c73c4f0bfaa4fd65d0ff88747b18` | 16 |
| `hand/OCR/line_OCR/ctc/__init__.py` | `a0b2905e90214235d2b456240fff2556a90944254307c4f2c0effe103a21b097` | 17 |
| `hand/OCR/line_OCR/ctc/main_line_ctc_syn.py` | `9a8d03c772b7a3bd3e92be9ca761793ab13a3e37c3422a9f65bea681027f59d4` | 7,151 |
| `hand/OCR/line_OCR/ctc/main_syn_line.py` | `484d8292b5c924246061598440e005269b757a9028381676942a53b16b78e4d5` | 8,857 |
| `hand/OCR/line_OCR/ctc/models_line_ctc.py` | `d825fdcf27b0275992728b04eeb5253862472e89de832cc4eb88863d3cc930d3` | 2,690 |
| `hand/OCR/line_OCR/ctc/trainer_line_ctc.py` | `661d5027af9aa6abbe3cfa1a6e884610adf1fb77cc6c8e8b61f7c7024038c6cb` | 5,293 |
| `hand/OCR/ocr_dataset_manager.py` | `514d6ed27fb1c37ea2e91673f9d750f23345e0e7d669e80bbfa609f1842b7b63` | 85,108 |
| `hand/OCR/ocr_manager.py` | `a0420e7eabb63304aff388e26d07a7b54a82fb3c2d76b1575161cd815e8a3a09` | 5,866 |
| `hand/OCR/ocr_utils.py` | `4544bbf157e27aa17ce99d7099448476c3143a654adc869c1aa84968574b8a7f` | 2,696 |
| `hand/__init__.py` | `a2f82e3f8c334040cd82e733c2266784c9b875145572f9f3987adf42d95108d4` | 15 |
| `hand/basic/__init__.py` | `0feeb664b42b08e4ec6cfcdf7af2006243a4403b66c7581c0926bff2e293457b` | 1,810 |
| `hand/basic/generic_dataset_manager.py` | `913bb39ffbcc6552b9ded10eea7eb4851f30077c3fa98ab38b5f769348c1536e` | 19,460 |
| `hand/basic/generic_training_manager.py` | `9fdcfbc45f33a4de688a4d842fb384211ecad2be77723c0301876f3eb522677f` | 38,898 |
| `hand/basic/metric_manager.py` | `d99ed6ebf2a1a7e3bba2136f4eeea289b17cc5fb2d03675b81d424e91642011f` | 22,991 |
| `hand/basic/post_pocessing_layout.py` | `2080640e80767b29b621ea5e4c689ae46e866ab09c5d4270f117be3d91473981` | 10,820 |
| `hand/basic/scheduler.py` | `17948748876b6d934bf9395b8ab921cc6c05ea59e004d5ae2d0f60a5678f5877` | 3,359 |
| `hand/basic/t5_post_processing.py` | `073a420ed466d3ed947bf5f9f56b29d0a986e008864d3f05bba2f64dea5c2ac9` | 17,214 |
| `hand/basic/transforms.py` | `f023352f5ae3e284742e761485d04f6b05d6759b93a7ad93fa7dc6d3713d610b` | 17,180 |
| `hand/basic/utils.py` | `f3e830eaeeff09eed28c9cc0c874d6485fab184ad4f4e50cbb8c2d56dce35376` | 8,726 |
| `hand/models/__init__.py` | `ffb8b3962dcfd7c01890ac75f659afd1a49730316e61054da0efa1a1937298d7` | 261 |
| `hand/models/baseline/__init__.py` | `386e45a99523392bb898de03ada1f7b3964683c796490b9e9316fca573258053` | 480 |
| `hand/models/baseline/attention.py` | `8117bb575e5261fd6ec6eec2688a601c552b5c1a369dd9290989255aaf34f49a` | 20,595 |
| `hand/models/baseline/dan_decoder.py` | `576b42ff13fc5ea40ace1c7ccd70e7dfe7328c6df1b75dcd77d7a4802a9d7660` | 16,697 |
| `hand/models/baseline/fcn_encoder.py` | `6010644e1a1549a76793c36f2dfc5e660e0fafd9aed3de01e30ed6ca1450b086` | 7,228 |
| `hand/models/baseline/spec_heads.py` | `175bd247256898b528e0546681bbac181c982c81f00a1132cad1b1789e1e2b17` | 2,208 |
| `hand/models/experimental/README.md` | `5eb7f834b1c2ce87526738a116a368ead35e8b0701199a52ab91327fa24bbd96` | 2,746 |
| `hand/models/experimental/__init__.py` | `2f43c152ad202be91fa45fb99f0af19209cdb51e41a402f9c2f41f59aeb7d132` | 296 |
| `hand/models/experimental/advanced_decoder.py` | `58651ab69fe4e8f914cf3537473c1be0b071a15da0dbf71cf20f151c99525ebe` | 8,312 |
| `hand/models/experimental/complete_hand_model.py` | `98b2d4a6b49a912a3b92aa2a671da2a37adeef61b6a63f3d18cf874baffae224` | 11,069 |
| `hand/models/experimental/compute_metrics.py` | `a18dd0e410b0f64343e8871cffebd3e75815e878bcfff6d93eb1c2a4d133dbe4` | 11,781 |
| `hand/models/experimental/encoder_components.py` | `dcd268aa6f151af0acccfe7e2b7cd6e1ae98bd2b2beaf1776eccc495ab86bfea` | 11,999 |
| `hand/models/experimental/hand_decoder.py` | `94881a8965090be9a1090331165487d1433871f2d620f1ef0a01c01613ebf807` | 10,891 |
| `hand/models/experimental/hand_encoder.py` | `7267bab9f085c4497a2e4aac03b9375d1dbe7335c4d91845deacfee61cb10700` | 11,182 |
| `hand/models/experimental/memory_attention.py` | `0853b2e23c66327b0cd6b2d39ed5639016e7502cbeadcde149c0095cd58256d8` | 6,914 |
| `hand/models/experimental/msap.py` | `a9bf8c970de50bbfaecb28689bb0ad9abe764842511b5bffd806787000b0b0b6` | 15,028 |
| `hand/models/experimental/train_curriculum.py` | `9be01e0f08912d3cd2c92ee8645b5020d96ddf3484232dfe24e9e2aa00b55695` | 15,248 |
| `hand/models/experimental/train_multigpu.py` | `c6a68d7eea686d7b5f1a071e354c30bed4e54762fc62de3684eb7c39c5f3c1f2` | 23,719 |
| `hand/models/experimental/trainer_advanced.py` | `ef57ec108eb4ded3cb7cb50f0ce57eeeca3691a724e5eefcbe363e2b325290c5` | 21,077 |

## Library — hand_v2/

| File | SHA-256 | Bytes |
|---|---|---:|
| `hand_v2/README.md` | `b2878104f8e0262564dd32c1cda3a01aa5e67c3a3fdbea3d555d7c5915c5a0ec` | 1,463 |
| `hand_v2/__init__.py` | `c9c17566620c8d174b49052f1ea8de0c21924673f2c58944c69ba4b235ecdb97` | 587 |
| `hand_v2/data/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0 |
| `hand_v2/data/bucketing.py` | `88bd1ec6a1a66eb96e1b00a4a9fd5caf146c07c0babd267e6b6d3681eeab9672` | 3,063 |
| `hand_v2/data/format_new_datasets.py` | `72b44acfb8f814e51605e48c066b132490ed87483c7756865a835dc16c051b59` | 4,733 |
| `hand_v2/data/format_read_dan_splits.py` | `208a0dfa9a5062977b485558a7959a1e6dbbd1b2e9d62507a62103e312aad724` | 6,032 |
| `hand_v2/data/format_rimes_local.py` | `20a5a2a37c4eb0502e0fb2750872bc9e9c2745760f963d44316768c27f8b1749` | 7,528 |
| `hand_v2/data/manifests.py` | `2a0bdd17515c6363bdd778d3f2119e1b57ed7b6e6068854c2830db0ff2a7d53b` | 15,655 |
| `hand_v2/eval/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0 |
| `hand_v2/eval/dump_predictions.py` | `8617aa1376ab7ef90f58e5348a3b1c870beb0a9cd86ece7890ec043fc78ec683` | 4,999 |
| `hand_v2/eval/recompute_layout_metrics.py` | `7d539b06f03d1536cbf376fb5675ace339d43eff8d9d180f074f272aadade8bb` | 9,898 |
| `hand_v2/metrics/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0 |
| `hand_v2/metrics/layout_metrics.py` | `617763e271075fc133c02801aa575bcd2b93f087da7db3f1fd2ac7bf98bc17b9` | 12,788 |
| `hand_v2/models/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0 |
| `hand_v2/models/dancer_encoder.py` | `b1431871e9abe8ed22995937f46bdfa6531402e7fd437dcdb75ff7af845cb400` | 13,936 |
| `hand_v2/tests/test_charset_tokens.py` | `9e6f9f4183bc5f90bd1a3273024a9f9b2a6f33b327d78e6ad5e8665509738fc8` | 6,680 |
| `hand_v2/tests/test_dancer_encoder.py` | `4fb45d9c1bde6ac6407ee9abfe0155e90cf2fdba1838e1c4c18adffb52c3e1ae` | 6,571 |
| `hand_v2/tests/test_fast_decode_paths.py` | `66fee6be30b3d6c83922e71ff03c2ee8180a076ad413d46153426ca487c91581` | 7,991 |
| `hand_v2/tests/test_layout_metrics.py` | `ff9620172beb9dd26d42dd331269cfafaa8aad762d3097dd6d8fafa88bd0547b` | 6,737 |
| `hand_v2/tests/test_layout_metrics_vs_dan.py` | `8962a191b29a11781478e68a6b37beb773190d049c4ca0f61a9695cd669c1135` | 3,661 |
| `hand_v2/tests/test_sync_free_equivalence.py` | `219a7c297e7e3a150f044dc6ef0c62bd51a0eedd3b814d7fbcd93e1878240615` | 8,457 |
| `hand_v2/train.py` | `9e07e3a45832ae2276ead0d028a8bb9c8abdd71b6de8ab14e25ee46a2fea8595` | 10,187 |

## Entry points — tools/

| File | SHA-256 | Bytes |
|---|---|---:|
| `tools/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0 |
| `tools/audit_corpus_text_overlap.py` | `6ccd2bfee49c62ca8eb368f97549987e3f67db09ed11c8b564221d880d2f5c2c` | 5,991 |
| `tools/audit_dataset_integrity.py` | `44c80fbb5d546eb3866ba3c058d26b2c32a2e244f07fa058ce5c70521c8107b0` | 13,247 |
| `tools/audit_khatt_fixed_text.py` | `c23aed9eb9b6114bca77b918a411b07fc5bde25e2a487ca21f06961e80988c93` | 11,103 |
| `tools/efficiency_bench.py` | `cf97698d8fce9ce3adcc296402ba27cec69f03f250bbd11a0e8f9c584b671e35` | 17,237 |
| `tools/efficiency_combined.py` | `744727655973203b6cc188458f094968155d2679f3c36be41f2203a4c6ed5033` | 14,912 |
| `tools/evaluate_hand.py` | `7d599f859d3fe7cd5e7d0e170c0f8968c1f14617a916867ea5e1fcfa389a4e75` | 18,980 |
| `tools/graph_decode.py` | `1850cfd43c5441f27a86e006d9ed730e5e26031edf15baa94ec9b1c66955f8ba` | 14,201 |
| `tools/make_tables.py` | `f9ef45b8dcb984d21fa2a967095e96cea6c271be0661416e8285b9fe39c010ed` | 21,893 |
| `tools/reproduce_baseline.py` | `db6af53db7915eeffbebc2c550820101a1e0c4d0c3239527855d250f9238e65e` | 10,396 |
| `tools/seed_variance_analysis.py` | `3a6ae9e48c337c8623df33534cf5864b6a430cc03eac1cb31b4fb1db7f32fdc2` | 11,287 |
| `tools/spec_decode.py` | `206e2d1e16f7c5b18d320ef49a73d3ac4f3d64403da5d7e915bde4f67c772123` | 13,136 |
| `tools/train_hand.py` | `ee1db95f8d3d5c0ba7b35556c67f2ec285c233cb21af5e216b2105b7daaa4944` | 22,370 |
| `tools/train_spec_heads.py` | `610080dc6dc5634d950858263bd9f937ed99783e3543d79555135bd57f3889e2` | 7,285 |
| `tools/validate_install_cpu.py` | `0be2744cf38b10bdf1cd919425be73cc75c26787b902430bad0e26a97215c4e4` | 23,637 |
| `tools/verify_exact_decoding.py` | `7772b81305112d27f749c7f084e33b46c24fb815a383ad6476808e0ec64276a8` | 5,066 |

## Reproducibility scripts — scripts/

| File | SHA-256 | Bytes |
|---|---|---:|
| `scripts/setup_dan_fonts.sh` | `d08a7b2157204271e649d815188341731e6f60add22473bb769eba6db2069a6e` | 3,703 |
| `scripts/setup_dataset_links.sh` | `bf5e16b76f63490417f74634abfac2e306078918b284fceb2adbcd508eb89507` | 3,687 |
| `scripts/verify_dan_fonts.py` | `b9d69eb5d97295fe0c62a687bae4fcfcc473c7e022d24a46f83273c76a1acf80` | 4,739 |

## Configuration — configs/

| File | SHA-256 | Bytes |
|---|---|---:|
| `configs/README.md` | `1277153781a28b7766a347b1e0bca860b9caf6ac542f80d4bdddb90f39e6093c` | 1,491 |
| `configs/datasets_registry.yaml` | `a4e496d05ed98f8e0415f0b2d2bf4b29df97e6906acd8cdbb023d1352b86d8ac` | 9,117 |

## Release payload — licences, notices, inference contract, model configuration

| File | SHA-256 | Bytes |
|---|---|---:|
| `release/NOTICE.md` | `145d977842610dfb9af33fe848bacf3ccc156b8ec811d697256f80f51f53eca1` | 17,550 |
| `release/PARITY_CPU.json` | `db5a3f043b181efac0e0ec758822245671d09ccf4492f2219ade9bfa0c10bf54` | 10,108 |
| `release/hand-read2016-page/.gitattributes` | `7e63903f3514a8ffc7463e309944bc0a70f1b6dc21f3741773b51915e490aad5` | 150 |
| `release/hand-read2016-page/charset.json` | `f54b3f596418572315e72e262cf57e3088ee429e36ea532db1fdf8bbf0a21af9` | 1,240 |
| `release/hand-read2016-page/config.json` | `c7e554cd5d5db02aa0633917f8d3bd3752d52d431c1cc4286c1571b043479531` | 1,353 |
| `release/hand-read2016-page/preprocessor_config.json` | `cb9153533612ae17492474171e160e26e5ef455600d8d85ac959980730150d01` | 764 |
| `release/hand-read2016-page/spec_heads_m5.json` | `691ccac0c761740c4c74507087957fc0211178ce4778887f6c2b79de6c78ae70` | 355 |
| `release/hand_release/__init__.py` | `7e4768d9280b68a0768adb95ca7aa52dbff488a2224d7eadfb2815b856f9b447` | 449 |
| `release/hand_release/inference.py` | `1eaf04a7f3d83c79a13a95029568079a73725c0877a00a02d09d2fbf8ed115eb` | 28,382 |
| `release/licenses/LICENSE-CeCILL-C.md` | `405e0890e5997f766bfe0adcfad381077749b6c615d41dc4effb0baf271ada9f` | 21,958 |
| `release/licenses/LICENSE-MIT.txt` | `c1eff5cff0bd189a8f69dc0e262dcb7cf2b8b1bd639dfa14fe52162d995a707f` | 1,075 |
| `release/tools/claim_language_check.py` | `8bf6f4dbeaa2552935bb614fff00afc3b8f3658a3366935e44df37017a22ceed` | 6,501 |
| `release/tools/evaluate_release.py` | `5227bcfec08748dc38ee84a68a131c0295a6e8fbd92c7ede99ce493862c2e3f7` | 10,750 |
| `release/tools/export_release_checkpoint.py` | `ced4d7a010d16ea3b283cf64939147d4ac2df8131a3fe5640a06bbb413e802c1` | 11,300 |
| `release/tools/generate_manifest.py` | `9e1f3e0fa720581da80d299131cc6b3fe17a606ace54dd6460f4ee8a532e0e5c` | 5,125 |

## Reproducibility artefacts — run records, profiling, split manifests

| File | SHA-256 | Bytes |
|---|---|---:|
| `experiments/README.md` | `c1ee79adfeb4ffb9f1fb0b880ac1d02f357d25bbf714a56335ace192db2621cf` | 3,116 |
| `experiments/TEST_ACCESS_LOG.md` | `c690d6f131db351d284647a8cebcc5082c153c4efe5ad43e7e711afa31f54c99` | 3,196 |
| `experiments/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0 |
| `experiments/benchmark_suite/__init__.py` | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0 |
| `experiments/benchmark_suite/manifests/IAM_page_aachen.json` | `65d4c99cd9a0d8f51c47a3d611410cf7c35555b8b35c79171f818d0148db6b2a` | 287,410 |
| `experiments/benchmark_suite/manifests/READ_2016_double_page_sem_dan.json` | `87507744bab31bf1e67374a69b854095573db4eb2999c9c4e6983514375b6e67` | 110,751 |
| `experiments/benchmark_suite/manifests/READ_2016_page_sem_dan.json` | `f86ef07305ed5d43b6d15901222839b5f61c592e26bc0ba4078bf90098c71f30` | 174,723 |
| `experiments/benchmark_suite/manifests/READ_2016_paragraph_dan.json` | `aaa2e7e1f5d00c24e7f4d93a83f76853be8a93a8f186c80ada2b5e4bc0185ee0` | 825,406 |
| `experiments/benchmark_suite/manifests/READ_2016_triple_page_sem.json` | `7356379c1c0062ea3b6ce1b4ff7d099f9cca1da3529b6e36eaa8fc2b24fed0f8` | 87,833 |
| `experiments/benchmark_suite/profiling/anchor_dan_official.json` | `baaee9f66a6e941617bc5fd14382e808d222f93441d427f293f3c5858e69d621` | 1,296 |
| `experiments/benchmark_suite/profiling/b3a_vs_anchor_valid.json` | `e46b7d18bebf2f3da99dfbdb591c64b89490f3e1700d9a379cafbae4668eb519` | 12,696 |
| `experiments/benchmark_suite/profiling/e4_spec_decode_test.json` | `cb4c2effedb5e11d378d92fd4b01ea88f8cf9e88ffb61d1e1e06f831fbbda82a` | 336,124 |
| `experiments/benchmark_suite/profiling/e4_spec_decode_test_fp32.json` | `b70629459e89bd87d52a3dc4e5ce71ad05eae61af225a57b7aef878ce6269f37` | 336,101 |
| `experiments/benchmark_suite/profiling/e4_vs_anchor_efficiency.json` | `dfd9ca018bf9aba32c01b34f9b964f993f69b4267832a5eeef1e3a2ec85fa4f1` | 65,288 |
| `experiments/benchmark_suite/profiling/e4_vs_anchor_test.json` | `c3a8ecc47ae02ec4700b5e33aa95689c943da2a9fc77fc57478bcf4fd4ed7c32` | 12,469 |
| `experiments/benchmark_suite/profiling/e4_vs_anchor_valid.json` | `3941dc90cf21c40c35795a8a17c1e3ce06a4908c32b9d87f8985a5285b7517a4` | 12,660 |
| `experiments/benchmark_suite/profiling/e5_vs_anchor_valid.json` | `56d96dae8e3a15ff1e9b972e1fc38d78a40547f00bb0cb70951dfad0c44e3abf` | 12,656 |
| `experiments/benchmark_suite/profiling/efficiency_combined_test.json` | `35f799daabf9b148317bf22107f88dac27780434c8a7c93dc5a5f745d0042e2c` | 25,190 |
| `experiments/benchmark_suite/profiling/efficiency_hand_vs_dan.json` | `d3e8d4055a0edfd1daa412fd553325d2bf7bd8ef8ebf5d5c4b3a1418b165f4e6` | 66,468 |
| `experiments/benchmark_suite/profiling/efficiency_hand_vs_dan_uncontended.json` | `34eef1e95925c50116acbe0a5fa44c2a4ab659c251059749ca158912c06bcc3e` | 66,550 |
| `experiments/benchmark_suite/profiling/exact_decoding_equivalence.json` | `9d43ec1c73fa2e6c22d5f6732ee72a77d45ac8993b61bf88f1fac3ae9175f0a9` | 895 |
| `experiments/benchmark_suite/profiling/seed_variance_test.json` | `b482f5e4dceede1b9c8bb09d2cb96a81b11cd71a384dd634a7ab910f2b16843e` | 34,961 |
| `experiments/benchmark_suite/profiling/seed_variance_valid.json` | `850b8407cf43347f67892098be1ee14de4d8799e172d9c59435d64daf53b46ec` | 25,979 |
| `experiments/benchmark_suite/profiling/spec_decode_test.json` | `ba5b8c876075d8480f1d797dd18a5ff15e40346bdf71ec02e9c84eaba27c4cda` | 338,510 |
| `experiments/benchmark_suite/profiling/spec_decode_test_fp32.json` | `f7c514275e8040d1723f10b6426ffeef18270f7dc7e02c8f453d78a8e2e9df02` | 162,069 |
| `experiments/benchmark_suite/profiling/spec_heads_m5_history.json` | `bd3d7fd6f622998e253591844afa1c81360dd2b1ba51d1acfa1f6896a370709e` | 86,238 |
| `experiments/benchmark_suite/record.py` | `48b536eb419eb289416b6290e7da038aec9874ab7253522278188adda4db61f1` | 8,947 |
| `experiments/benchmark_suite/registry/20260911T032022Z_s1_A1fixedR1_s0_b09a58.json` | `bee40b3df1da2ec71fa77de8a6fdb41b86a718a422dda3967a17416018d80595` | 6,239 |
| `experiments/benchmark_suite/registry/20260917T160949Z_e14_budget_1p26M_s0_bd9339.json` | `a819e635a02d12bcd6edfdef09d4144f58e51b01ab4d1399f56bc9f0e913d036` | 5,054 |
| `experiments/benchmark_suite/registry/20260917T160951Z_s1_A1fixedR1_s1_af4532.json` | `b4d242b58314ee1f9dae7485c3dd490b033c53172e25c3fa187bdd47e111eb0f` | 4,875 |
| `experiments/benchmark_suite/registry/20260919T101946Z_s1_A1fixedR1_s2_1baf26.json` | `b6e513b8b173373588affb2fef381049803d295b176415bdea8e00bd2929bdfa` | 4,980 |
| `experiments/benchmark_suite/registry/20260924T030209Z_b1_budget_cont_s0_1485fa.json` | `98de9cc6a8b78199f51477bb302392277bec0587b3ed93b138df33c589dbc110` | 27,037 |
| `experiments/benchmark_suite/registry/20260924T135940Z_e4_sharekv_s0_4c50d4.json` | `8e89d032ea2bec8b139a611929f2c7025185478a0f9f162109cd1875b52325fb` | 51,839 |
| `experiments/benchmark_suite/registry/20260924T135940Z_e5_depth6_s0_e554ad.json` | `1d63e2a827af8696417d7039abc80d0ac3bef93f33ff61129d5db3fd91f1a7e3` | 51,839 |
| `experiments/benchmark_suite/registry/20260924T150342Z_b3a_labelsmooth_s0_a61f5e.json` | `24706f5db4e9477745a8377b1bea0138874b350046dbbd5cb1d95cc65e7857a5` | 52,467 |
| `experiments/benchmark_suite/registry/20260925T201240Z_e4_sharekv_s0_d0408c.json` | `5a2e7da59a6a84ef04ebab3006e65bde5ccd39fe6209dd256d167a599fc65385` | 78,914 |
| `experiments/benchmark_suite/registry/20260925T201240Z_e5_depth6_s0_3583cf.json` | `3ddc52031158729ec57f99e4e28c39b6e5b69010aa99578338eba9e7535a9686` | 78,913 |
| `experiments/benchmark_suite/registry/20260925T211803Z_b3a_labelsmooth_s0_efff0c.json` | `eeb65ae04980bf04acd3cd4ca11874d3f6c7e557f0acf2bfcf1391026b2a8ac7` | 79,595 |
| `experiments/p0_3_khatt_l6_audit/corpus_text_overlap.json` | `66d89c992ecbcbd35518ee4528e6b63589c81b31f545c34b61ebc0fd47a2097a` | 10,415 |

## Reproducibility artefacts — measured metrics

| File | SHA-256 | Bytes |
|---|---|---:|
| `results_real/_summary.json` | `2b224734902feb5f59a7aa846160ac15fd4cb10522d66f4a2ffd4e63b7078fed` | 802 |
| `results_real/ahawp_paragraph.json` | `808c13605e99f07446af758b72261229535fb0f8eba18f50a76b9cf5bc340b72` | 859 |
| `results_real/iam_page.json` | `30e3b74e94eaf417072aa15b11f79152eb0e83c0a7b0406c0adf4c0fc531d030` | 1,002 |
| `results_real/khatt_paragraph.json` | `c39c7d7f11261a1225f22f5f53e680efca28efd15e9e1f3161545673174f2225` | 1,022 |
| `results_real/read_double_page.json` | `61f088d2756b6190a720a22317ab6eae2db8c54186e50d4bcb82736d7d6284e0` | 745 |
| `results_real/read_double_page_cov2.0.json` | `67c9450dab26748f2e1840c6c2f95e245ae699915fa588c86a16740d24013940` | 747 |
| `results_real/read_double_page_cov4.0.json` | `e9e3b68db16175ae6c80de11f4936a97b7be63b3c5dd98000caeca7db2430d54` | 747 |
| `results_real/read_double_page_cov8.0.json` | `e9889f5009e568635ee6f6d08d8eb82f999f4a461b029067ed29699bfc4221e8` | 746 |
| `results_real/read_page.json` | `3bcfff87da403e9b540c33d59dc44d261ef60c62b54b492aa8fcb31039980cb4` | 724 |
| `results_real/read_page_beam3.json` | `fdf02bfaed804bbc8a7729a1f75156a88596ed175590e6ee980a2401c62981ee` | 1,007 |
| `results_real/read_page_cov2.0.json` | `d354768384834c3f17f14cc96a75caf90b8ec278ddfe0a30f29f01f027fb8ea8` | 723 |
| `results_real/read_page_cov4.0.json` | `a7fa5b99b1e4a7ee4dcfbf4b43a2fc81ce321cea422f23b9c3ddac4d4e48bded` | 724 |
| `results_real/read_page_cov8.0.json` | `f2795a629cc943b9dd800754ef27082d09038d5b478b0eb39bf99e99cedd7401` | 725 |
| `results_real/read_triple_page.json` | `f27c3b0dbf09e531ee6e9192055408eddf2f1c5c3b81fb2aa50da23b0ce9a5a5` | 746 |
| `results_real/read_triple_page_cov2.0.json` | `d993e8e9546c1cd9edf9fbde5cfd269e9b26df6d73dadcd3e5e15835c71ef693` | 745 |
| `results_real/read_triple_page_cov4.0.json` | `eb2822f0a44808b5845fd20ee57c770fea7ef302b4fb470debdf23149c0124a4` | 747 |
| `results_real/read_triple_page_cov8.0.json` | `95484c66da5b805e7a2bcfa422a828fdeed0d459424326b4072f4afc7aeb69de` | 747 |
| `results_real/run_abl_line_fcn.json` | `52cac41eec17b5710b165396f6af422e1056506905267b38c12f65f997a54361` | 623 |
| `results_real/run_pg_control.json` | `383185510afac4dccb3c2ff4a2c8c68d151ad8b148f84f4a5c8d8ccd20e582ce` | 931 |
| `results_real/run_pg_repaired.json` | `d80ad28859a5e13bf7dd02d5e2fc7ce88844fe6aeb1b9b555222037a41f9d625` | 930 |
| `results_real/run_pg_tf04.json` | `efce0f99adfb77af9194740b53fa1c1e2190aed11481c0135d1543a01e7ea8d5` | 926 |
| `results_real/run_pg_tf06.json` | `1396af3de9825eb9b04615320777b0683d0b8d27bf9083e0e0fa979cd79a694d` | 928 |
| `results_real/run_read_page_ft_control.json` | `6a8683720884b9edd81cf6c45ee6e7e867ec006f86ef10c8c48f6088f1e23749` | 941 |
| `results_real/split_integrity.json` | `eeb12fd9f622539ddfc51baef0dc16b570fb9121f86d8b61dc4c2533b160ff93` | 3,970 |
| `results_recovery/_summary.json` | `e6d9710c32010ddfca9cd90580f73f4f61185fb9c47fae19f9ddde33869c68dd` | 10,469 |
| `results_recovery/ahawp_paragraph/metrics.json` | `fe15113f31301a6bfe161b70b802fc92caf2514a2b631998785603d502f43306` | 1,328 |
| `results_recovery/ahawp_paragraph/runtime.json` | `15ded8032a7a3e08f01666843bb30cfbe5ccd21aef73b9a8f3373dfb1f7878d3` | 715 |
| `results_recovery/experiment2/analysis.json` | `9a9917b14a80191bc7feed773fcc385a56b823bbcd8868a4cf7c5ac46878ce67` | 6,171 |
| `results_recovery/iam_page/metrics.json` | `3db0d6f88653b4560da67acd7759b25e874da1aea18dbc9175325ec0adeeafd7` | 1,323 |
| `results_recovery/iam_page/runtime.json` | `f565b245fb390e01fe295d9627a618d7ead2d30680fc93870e200cd91b1586d2` | 712 |
| `results_recovery/khatt_paragraph/metrics.json` | `ff1a7b31b41fdea71e1123d48a5f2a8679e65a4118563fb31a977a074f3b91c8` | 1,342 |
| `results_recovery/khatt_paragraph/runtime.json` | `dd4528a288fa081b99c26d689af313e9174b330ccbc71f9afe677aa486fa08f2` | 718 |
| `results_recovery/read_double_page/metrics.json` | `1386782dda47ef894ffb955a28f448c70cf61cdf4c9d51963d3a320997b682a3` | 1,422 |
| `results_recovery/read_double_page/runtime.json` | `8568eb57aaf8b8a9b8ff9c30077ec8caecf52ad5ff66d244be69494f3dd58b03` | 720 |
| `results_recovery/read_line/metrics.json` | `51d94aba55458adf55eb161c904d5a5a39d412b0d7adf945444a3b61cab9e6bb` | 1,340 |
| `results_recovery/read_line/runtime.json` | `bb1cc3522bc26e00960e9c5f478e39e3627199b77d1728119747a7061982b2a7` | 713 |
| `results_recovery/read_page/metrics.json` | `66a075bc51cf4ceec2a39d0c5fdc5cc82c975fb3335ce81afe693c22f0e0d5e9` | 1,400 |
| `results_recovery/read_page/runtime.json` | `38bf9367cfad5054c3f76d3640b1cb5360d7a18abcb96fcc1f1a57d9e4854b1a` | 708 |
| `results_recovery/read_triple_page/metrics.json` | `57947445e89aab2699152d9a50830c1c0b887db66bb4e3f3657ea903537eb408` | 1,418 |
| `results_recovery/read_triple_page/runtime.json` | `6c3f395598bed7791ac5757d89809ecfcef9510555fa91dfcba4edd24e1c4e74` | 724 |

## Stub directories — README only; contents are git-ignored

| File | SHA-256 | Bytes |
|---|---|---:|
| `data/README.md` | `c1bd31987ccd7ddc59428bc4c7cf8b6d696b2952b69a3e1df5eb7549264b7e4e` | 7,956 |
| `models/README.md` | `9a880852fd29a8eb374522e649de7a0edbb6f90e8941e28d7c0a54eca29f4ef2` | 1,940 |
