import os
import time
import requests

# Output directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PAPERS_DIR = os.path.join(BASE_DIR, "../backend/papers/dl_papers")
GUIDES_DIR = os.path.join(BASE_DIR, "../backend/papers/writing_guides")

os.makedirs(PAPERS_DIR, exist_ok=True)
os.makedirs(GUIDES_DIR, exist_ok=True)

# ── 15 DL Papers ──────────────────────────────────────────────────────────────
DL_PAPERS = [
    {
        "filename": "attention_is_all_you_need.pdf",
        "url": "https://arxiv.org/pdf/1706.03762",
        "title": "Attention Is All You Need",
        "year": 2017
    },
    {
        "filename": "resnet.pdf",
        "url": "https://arxiv.org/pdf/1512.03385",
        "title": "Deep Residual Learning for Image Recognition",
        "year": 2015
    },
    {
        "filename": "gan.pdf",
        "url": "https://arxiv.org/pdf/1406.2661",
        "title": "Generative Adversarial Networks",
        "year": 2014
    },
    {
        "filename": "bert.pdf",
        "url": "https://arxiv.org/pdf/1810.04805",
        "title": "BERT: Pre-training of Deep Bidirectional Transformers",
        "year": 2018
    },
    {
        "filename": "alexnet.pdf",
        "url": "https://arxiv.org/pdf/1404.5997",
        "title": "ImageNet Classification with Deep Convolutional Neural Networks",
        "year": 2012
    },
    {
        "filename": "dropout.pdf",
        "url": "https://arxiv.org/pdf/1207.0580",
        "title": "Improving Neural Networks by Preventing Co-adaptation of Feature Detectors",
        "year": 2014
    },
    {
        "filename": "adam.pdf",
        "url": "https://arxiv.org/pdf/1412.6980",
        "title": "Adam: A Method for Stochastic Optimization",
        "year": 2014
    },
    {
        "filename": "unet.pdf",
        "url": "https://arxiv.org/pdf/1505.04597",
        "title": "U-Net: Convolutional Networks for Biomedical Image Segmentation",
        "year": 2015
    },
    {
        "filename": "yolo.pdf",
        "url": "https://arxiv.org/pdf/1506.02640",
        "title": "You Only Look Once: Unified, Real-Time Object Detection",
        "year": 2015
    },
    {
        "filename": "gpt3.pdf",
        "url": "https://arxiv.org/pdf/2005.14165",
        "title": "Language Models are Few-Shot Learners",
        "year": 2020
    },
    {
        "filename": "vggnet.pdf",
        "url": "https://arxiv.org/pdf/1409.1556",
        "title": "Very Deep Convolutional Networks for Large-Scale Image Recognition",
        "year": 2014
    },
    {
        "filename": "batch_norm.pdf",
        "url": "https://arxiv.org/pdf/1502.03167",
        "title": "Batch Normalization: Accelerating Deep Network Training",
        "year": 2015
    },
    {
        "filename": "word2vec.pdf",
        "url": "https://arxiv.org/pdf/1301.3781",
        "title": "Efficient Estimation of Word Representations in Vector Space",
        "year": 2013
    },
    {
        "filename": "ddpm.pdf",
        "url": "https://arxiv.org/pdf/2006.11239",
        "title": "Denoising Diffusion Probabilistic Models",
        "year": 2020
    },
    {
        "filename": "vit.pdf",
        "url": "https://arxiv.org/pdf/2010.11929",
        "title": "An Image is Worth 16x16 Words: Transformers for Image Recognition",
        "year": 2020
    },
]

# ── 5 Writing Guides ───────────────────────────────────────────────────────────
WRITING_GUIDES = [
    {
        "filename": "how_to_write_research_paper.pdf",
        "url": "https://www.microsoft.com/en-us/research/uploads/prod/2016/07/How-to-write-a-great-research-paper.pdf",
        "title": "How to Write a Great Research Paper",
        "year": 2016
    },
    {
        "filename": "neurips_reviewer_guidelines.pdf",
        "url": "https://neurips.cc/Conferences/2024/ReviewerGuidelines.pdf",
        "title": "NeurIPS Reviewer Guidelines",
        "year": 2024
    },
    {
        "filename": "icml_submission_guidelines.pdf",
        "url": "https://icml.cc/Conferences/2024/StyleAuthorInstructions.pdf",
        "title": "ICML Submission Guidelines",
        "year": 2024
    },
    {
        "filename": "writing_good_ml_papers.pdf",
        "url": "https://arxiv.org/pdf/2204.13313",
        "title": "Writing Good Machine Learning Research Papers",
        "year": 2022
    },
    {
        "filename": "common_mistakes_ml_papers.pdf",
        "url": "https://arxiv.org/pdf/2310.03819",
        "title": "Common Mistakes in Machine Learning Papers",
        "year": 2023
    },
]


def download_pdf(url: str, filepath: str, title: str):
    if os.path.exists(filepath):
        print(f"  ✅ Already exists: {title}")
        return True

    print(f"  ⬇️  Downloading: {title}")
    try:
        headers = {"User-Agent": "Mozilla/5.0 PaperPilot/1.0"}
        response = requests.get(url, headers=headers, timeout=30)

        if response.status_code == 200 and "application/pdf" in response.headers.get("Content-Type", ""):
            with open(filepath, "wb") as f:
                f.write(response.content)
            size_kb = os.path.getsize(filepath) / 1024
            print(f"  ✅ Saved ({size_kb:.1f} KB): {title}")
            return True
        else:
            print(f"  ❌ Failed (status {response.status_code}): {title}")
            return False

    except Exception as e:
        print(f"  ❌ Error: {title} → {e}")
        return False


def main():
    print("\n🚀 PaperPilot — Downloading Knowledge Base")
    print("=" * 50)

    success, failed = 0, 0
    failed_list = []

    # Download DL papers
    print("\n📄 Downloading DL Papers...\n")
    for paper in DL_PAPERS:
        filepath = os.path.join(PAPERS_DIR, paper["filename"])
        ok = download_pdf(paper["url"], filepath, paper["title"])
        if ok:
            success += 1
        else:
            failed += 1
            failed_list.append(paper["title"])
        time.sleep(1)  # be respectful to servers

    # Download writing guides
    print("\n📝 Downloading Writing Guides...\n")
    for guide in WRITING_GUIDES:
        filepath = os.path.join(GUIDES_DIR, guide["filename"])
        ok = download_pdf(guide["url"], filepath, guide["title"])
        if ok:
            success += 1
        else:
            failed += 1
            failed_list.append(guide["title"])
        time.sleep(1)

    # Summary
    print("\n" + "=" * 50)
    print(f"✅ Downloaded: {success}/20")
    print(f"❌ Failed:     {failed}/20")

    if failed_list:
        print("\n⚠️  Failed downloads (download manually):")
        for title in failed_list:
            print(f"   - {title}")

    print("\n✅ Done! Run scripts/ingest_papers.py next.\n")


if __name__ == "__main__":
    main()