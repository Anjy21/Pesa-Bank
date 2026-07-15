tar -xzf pesaflow_app_repo.tar.gz -C pesaflow_app && cd pesaflow_app
# create a new PUBLIC repo on github.com called pesaflow-retention-app
git remote add origin https://github.com/YOUR_USERNAME/pesaflow-retention-app.git
git branch -M main
git push -u origin main
