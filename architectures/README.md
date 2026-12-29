# Neural architecture lab

Train a small network on a CPU, inspect its intermediate tensors and change one part of the computation. Start with **[RNN memory](rnn/playground.ipynb)**. Predict what happens if you erase the hidden state halfway through the sequence, then run the last cell to test your prediction.

Each folder has a notebook and a short PyTorch implementation. The training loop lives in the notebook so you can edit it. Each run starts from random weights and generates data locally. No model downloads, GPU, ROS installation or API keys are needed.

| Playground | Parameters at defaults | What to investigate | Code |
|---|---:|---|---|
| [RNN](rnn/playground.ipynb) | 338 | How long can a recurrent state retain the first sign in a stream? | [Recurrence](rnn/model.py) |
| [CNN](cnn/playground.ipynb) | 98 | Which filter detects a stroke, and what happens if we remove its response? | [Convolution and pooling](cnn/model.py) |
| [Attention](attention/playground.ipynb) | 176 | Can learned queries find the right value in a shuffled table? Compare additive and scaled dot-product scores. | [Query, key and value lookup](attention/model.py) |
| [Transformer](transformer/playground.ipynb) | 9,222 | Can a causal decoder copy four symbols when it has to use its own predictions? | [Multi-head attention and decoder](transformer/model.py) |

## Run locally

From the repository root on Linux, use the following commands for a fresh environment. The CPU setup was tested with Python 3.12. Skip installation if this folder already contains a prepared `.venv`.

```bash
cd architectures
unset PYTHONPATH
python3 -m venv .venv
.venv/bin/python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.9.1+cpu
.venv/bin/python -m pip install -r requirements.txt
./launch.sh
```

Open the loopback URL printed in your terminal. Select a folder and open `playground.ipynb` with its own Python 3 kernel. Use **Shift+Enter** to step through the experiment. After changing a setting or editing `model.py`, use **Restart Kernel and Run All Cells**. Stop the server with Ctrl+C in the terminal.

The notebooks assume the working directory is the notebook's own folder, as in JupyterLab. To preserve your experiments, duplicate the notebook in that folder and give the copy a descriptive name. Keep private outputs in an ignored `runs/` directory.

## Reading shelf

These are teaching examples of selected mechanisms. The papers cover more extensive architectures and experiments. Run `.venv/bin/python fetch_papers.py` from this directory while online to place personal reading copies beside the notebooks. Existing files are skipped. PDFs are excluded from Git.

| Paper | Focus while reading |
|---|---|
| [Elman · Finding Structure in Time (1990)](https://people.engr.tamu.edu/rgutier/web_courses/cpsc636_s10/elman1990findStructureTime.pdf) | Follow the context feedback into the next time step. Which line in the RNN implements that path? |
| [LeCun et al. · Gradient-Based Learning Applied to Document Recognition (1998)](https://cs.nyu.edu/~yann/2010f-G22-2565-001/diglib/lecun-98.pdf) | Compare LeNet-5's stacked feature maps with the single convolution and global pooling here. |
| [Bahdanau, Cho and Bengio · Neural Machine Translation by Jointly Learning to Align and Translate (2014 preprint)](https://arxiv.org/abs/1409.0473) | Follow one alignment score through normalization to the weighted sum. |
| [Vaswani et al. · Attention Is All You Need (2017)](https://arxiv.org/abs/1706.03762) | Read sections 3.2 and 3.5. Compare the paper's positional encoding with the learned position table in the decoder. |

## Repeat an experiment

Keep the seed fixed while changing a single setting. Then repeat with a few seeds. Scores on fresh random draws can include repeated examples. To test transfer, change the data distribution, for instance by increasing delay or noise. Scores from different tasks are not directly comparable.

| Model and seed | Change | Prediction | Result | Next test |
|---|---|---|---|---|
| RNN, 7 | Reset state after four steps | Binary recall falls toward chance | | |

## Check the lab

From this directory, the first command checks model behavior. The second runs the notebooks in separate kernels and verifies that the plots render without overwriting your files. Pass a folder name to check just one notebook.

```bash
unset PYTHONPATH
.venv/bin/python -m unittest -v test_models
.venv/bin/python check_notebooks.py
.venv/bin/python check_notebooks.py attention
```
