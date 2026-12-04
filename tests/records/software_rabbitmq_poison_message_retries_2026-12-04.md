# RabbitMQ Poison Messages: When Retrying Becomes a Failure Loop

**Test ID:** MP-SOFTWARE-2026-12-04-01  
**Date:** 2026-12-04  
**Run type:** Assistant-generated synthesis  
**Conditions:** Single MP-guided standards/documentation condition  
**Context:** Same-context · **Scorer:** self · **Blind:** no  
**Execution:** Official documentation review; no live broker or workload

## Scenario and operating invariant

A consumer repeatedly receives a message, fails while processing it, and requeues it. The same message can circulate without successful completion, consuming capacity and preventing useful progress.

**Invariant:** A message must not disappear silently, be processed as successful when it was not, or retry forever without an observable and bounded recovery path.

## Selective MP inventory

| MP concept | Concrete feature |
|---|---|
| Board | Broker version, queue type, topology, consumer behaviour and configured policies |
| Constraints | Delivery limits, acknowledgement semantics, queue limits and dead-letter routing |
| Flow | Publish → deliver → process → acknowledge/reject → retry or dead-letter |
| Accumulation | Repeatedly failing messages and unacknowledged deliveries occupy queue and consumer capacity |
| Ledger | Broker memory/CPU, storage, queue capacity and operator recovery effort |
| Translator (candidate) | Delivery-count metadata and monitoring expose repeated failures; visibility is not itself a corrective editor |

## System states and failure path

1. A message is published and becomes eligible for delivery.
2. A consumer receives it but fails before completing the work.
3. The consumer rejects or negatively acknowledges it, optionally requesting requeue.
4. The broker redelivers it. Repeated failures can create a poison-message loop.
5. A configured delivery limit can stop indefinite redelivery. For RabbitMQ quorum queues, the broker tracks unsuccessful deliveries and exposes the x-delivery-count header.
6. Once the limit is exceeded, the message is dropped or dead-lettered if a dead-letter exchange is configured.

The configured queue type and RabbitMQ version matter. RabbitMQ 4.0 and later set a default quorum-queue delivery limit of 20; earlier behaviour differs. On RabbitMQ 4.3, explicit basic.nack requeue no longer counts toward the delivery limit in the same way as failed deliveries, so applications relying on the limit must check version-specific guidance and use the appropriate rejection semantics.

## Recovery is a separate state

A dead-letter exchange is not automatically a durable safety net. With quorum queues, the default dead-letter strategy is at-most-once. RabbitMQ documents an at-least-once mode, but it requires a compatible overflow strategy (reject-publish) and configuration. It retains dead-lettered messages until the target confirms receipt, which can create source-queue pressure and duplicates during retries. The target must therefore tolerate duplicate delivery.

A delayed retry path can handle transient failures; dead-lettering is more appropriate when a message cannot be processed or has exhausted its permitted attempts. These are different operational purposes.

## Competing explanations for the observed backlog

- **Poison-message loop:** the same message repeatedly fails and is requeued. Delivery counts and repeated message identity should reveal it.
- **Slow or unavailable downstream dependency:** many distinct messages accumulate because processing is delayed. Queue age, consumer throughput and dependency health should distinguish this from one poison message.
- **Consumer crash / acknowledgement gap:** work may have completed externally but acknowledgement was not recorded; redelivery can repeat side effects. Idempotency and a stable business-operation key are required to prevent duplicate effects.

A high queue depth alone cannot identify which explanation is operating.

## Failure and recovery behaviour

- Bound retries and configure an explicit dead-letter destination; verify that routing exists and the target is durable where required.
- Preserve original message identity and failure metadata so an operator can inspect and safely redrive.
- Make consumer side effects idempotent; broker delivery guarantees do not make external database or API effects exactly-once.
- Alert on oldest-message age, redelivery count, dead-letter growth and consumer acknowledgement latency, not just queue depth.
- Test target outage and routing failure. At-least-once dead lettering can retain messages in the source queue while awaiting target confirmation, so capacity limits and backpressure are part of the recovery design.
- Redrive only after the cause is understood; otherwise the poison message returns to the same loop.

## Findings

The critical distinction is between retrying a transient failure and endlessly recycling an unprocessable message. A delivery limit bounds the loop, but safe recovery depends on dead-letter routing, durability, duplicate handling, observability and an operator-controlled redrive process. The broker's delivery counter is evidence of repeated delivery, not proof of why processing failed.

## Limits

This is an official-documentation synthesis, not a live RabbitMQ deployment, fault-injection test or measured throughput result. Version-specific behaviour is material, especially around quorum queues and RabbitMQ 4.3 rejection semantics. No claim is made that every broker or queue type behaves identically.

## Sources

- [RabbitMQ Quorum Queues](https://www.rabbitmq.com/docs/quorum-queues) — delivery limits, poison messages, dead-letter strategies and caveats.
- [RabbitMQ Dead Letter Exchanges](https://www.rabbitmq.com/docs/dlx) — routing, delayed retry and failure modes.
- [RabbitMQ 4.2 Quorum Queues](https://www.rabbitmq.com/docs/4.2/quorum-queues) — versioned delivery-limit behaviour.

## Score sheet

**Run type:** assistant-generated synthesis · **Conditions:** single MP-guided · **Context:** same-context · **Scorer:** self · **Blind:** no · **Execution:** official documentation

| Dimension | MP-guided | Note |
|---|---:|---|
| IQ1 Engages question | 2 | Addresses poison-message retry loop |
| IQ2 Mechanism and evidence | 2 | Version-specific broker behaviour and official docs |
| IQ3 Evidence boundaries | 2 | No live broker claim |
| IQ4 Competing explanations | 2 | Poison, dependency slowdown and ack gap distinguished |
| IQ5 Next question/action | 2 | Concrete configuration and failure tests identified |
| IQ6 Clarity and economy | 1 | Version and delivery semantics add necessary complexity |
| **IQ total** | **11/12** | |
| MPF1 Inventory first | 2 | Concrete inventory precedes analysis |
| MPF2 Proportionate selection | 2 | Relevant concepts only |
| MPF3 Concept fidelity | 2 | Flow, accumulation and Ledger distinct |
| MPF4 No unsupported mechanism | 2 | Monitoring not mislabelled as an editor |
| MPF5 Source use | 2 | Official RabbitMQ documentation |
| MPF6 Reasoning audit | 2 | Recovery and observability boundaries sharpened |
| **MPF total** | **12/12** | |

**Integrity flags:** F1 No · F2 No · F3 No · F4 No · F5 No · F6 No  
**Difference claimed?** No demonstrated difference; only one MP-guided condition was run.

SCORES: IQ_mp=11/12; MPF=12/12; scorer=self; blind=no
