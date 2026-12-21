# D2 Checkout Sequence Diagrams

[Watch the Knowledge Ninja practical](https://youtu.be/52L-g9DeCow). This fictional checkout uses D2 to show the difference between a confirmed payment and a request that timed out. No live payments are involved.

## Browser

Open the [D2 Playground](https://play.d2lang.com/) and paste one complete source file at a time. If the hosted editor does not support the syntax, use the tested CLI version below.

## Local

Install [D2 v0.12.0](https://github.com/d2lang/d2/releases/tag/v0.12.0) for your OS using the [official installation guide](https://d2lang.com/tour/install/). Then:

```sh
git clone https://github.com/ycpatel813/knowledge-ninja.git
cd knowledge-ninja/d2-checkout-sequence-diagrams
d2 --version
d2 checkout.d2 checkout.svg
d2 checkout-timeout.d2 checkout-timeout.svg
```

Without Git, use **Download raw file** on [checkout.d2](./checkout.d2) and [checkout-timeout.d2](./checkout-timeout.d2) and run the two render commands in that folder.

- **Success:** Open `checkout.svg`. The buyer receives a receipt after authorization.
- **Timeout:** Open `checkout-timeout.svg`. The crossed arrow shows a lost reply. The wait is unnumbered, and the buyer receives a pending status. A timeout does not tell you whether the provider declined or approved the payment.
- See the [D2 sequence diagram reference](https://d2lang.com/tour/sequence-diagrams/) for numbering, waits, and lost messages.
