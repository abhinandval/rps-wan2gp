# WanGP Runpod Serverless proof

This is deliberately one endpoint, one model, and one input: a `prompt` string.

It runs WanGP's `t2v_1.3B` model with fixed 832×480, 17-frame, 20-step settings. Submit it as an asynchronous Runpod `/run` job and poll `/status/<job-id>`.

```json
{
  "input": {
    "prompt": "A paper boat floating through a rainy city street"
  }
}
```

The successful result is `{ "video": "data:video/mp4;base64,..." }`. Videos over 7,500,000 bytes are rejected because their base64 form cannot safely fit Runpod's 10 MB async payload limit.

The image pins WanGP source revision `ed94632a9ec03ee8ede1e7949de5bd62b3adfd04`. Model weights are downloaded by WanGP when the first worker runs; they are intentionally not persisted in this proof. A cold start can therefore be expensive and is part of the fast-fail measurement.
