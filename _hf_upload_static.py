from huggingface_hub import HfApi

api = HfApi()
repo_id = "vivek-vibhuti/movielens-recsys-demo"
api.upload_folder(folder_path="webapp_demo/hf_static", repo_id=repo_id,
                  repo_type="space")
print("uploaded")
info = api.repo_info(repo_id, repo_type="space")
print("runtime:", info.runtime)
print("url: https://huggingface.co/spaces/" + repo_id)
