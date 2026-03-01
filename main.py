import argparse
from agent.prudence import Prudence
from configuration.config import Configuration

def main():
    parser = argparse.ArgumentParser(description="Prudence: AI Code Reviewer")
    parser.add_argument("pr_number", type=int, help="The pull request number to analyze.")
    args = parser.parse_args()

    config = Configuration()
    agent = Prudence(config)
    reviews = agent.analyze_pr(args.pr_number)
    
    for review in reviews:
        print(f"Review for file: {review.file}")
        if review.comments:
            for comment in review.comments:
                print(f"  - Line {comment.line}: {comment.body}")
        else:
            print("  No comments.")

if __name__ == "__main__":
    main()
