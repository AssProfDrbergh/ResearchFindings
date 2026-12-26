# Manage the public guide
1. Sign in to GitHub as the repository owner.
2. In [Settings → Pages](https://github.com/AssProfDrbergh/ResearchFindings/settings/pages), set Build and deployment → Source to **GitHub Actions** (one-time setup).
3. Open [Manage papers and publish guide](https://github.com/AssProfDrbergh/ResearchFindings/actions/workflows/publish.yml) and click **Run workflow**. Keep the main branch selected.
4. Choose **hide** and select the publication title, or **restore** to bring it back. Choose **publish** to rebuild without changing visibility.
5. Click the green **Run workflow** button. Wait for the run to succeed; the guide, paper pages, downloadable files and sitemap are rebuilt together.

Hiding is reversible: the original citation text remains in the public GitHub repository and git history; it is removed from the deployed site, not erased from GitHub or search caches. No password, credential or access token is required. Only the repository owner may change visibility through the workflow. No publications have been hidden initially.

For future additions, update the workflow's publication title options and the stable slug map along with source/citations.md.

Publication topics follow the author's topic-arranged CV. Set the topic number for new papers in source/topics.json (the numbers and labels are defined in scripts/build.py). Empty topics are omitted until a work in that topic is published. Publication type is separate from topic.
