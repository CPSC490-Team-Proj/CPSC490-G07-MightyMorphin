"""Run from the repository root: python3 prototype/run_mockup.py."""
import argparse
import uvicorn

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Run the connected materials workflow demo locally.')
    parser.add_argument('--port', type=int, default=8000)
    args = parser.parse_args()
    uvicorn.run('validation.mockup:create_app', factory=True, host='127.0.0.1', port=args.port)
