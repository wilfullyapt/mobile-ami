# EXPERIENCE — mobile-ami (pocket)

**SKU id:** `mobile-ami` / `amini`  
**Form:** Handheld Pi-class (or phone-SoC) + battery + OLED/buttons — **smartphone-replacement companion**  
**Role in family:** **Parent / personal** device — capture, decide on the go, **pair AMI-Kids**, reach **AMI-Stronghold** keep when away from glass  

**Siblings**

| Product | Repo | Role |
|---------|------|------|
| AMI glass | [ArtificialModularIntelligence](https://github.com/wilfullyapt/ArtificialModularIntelligence) | Wall Magic Mirror / Alexa-competitor |
| AMI-Stronghold | [AMI-Stronghold](https://github.com/wilfullyapt/AMI-Stronghold) | Home Proxmox + AI + ward keep |
| AMI-Kids | [AMI-Kids](https://github.com/wilfullyapt/AMI-Kids) | Screenless child; **you enroll it** |

## Human experience

Pocket AMI is offline-first voice + short glass. It beats a phone by being **yours**: local agents, mesh to home, parent controls for kids devices, no rent-seeking assistant lock-in. When home keep is up, pocket offloads heavy jobs and stays the **pairing remote** for AMI-Kids on school Wi‑Fi.

## Headspaces — target enable set (AMI-family alignment)

Runtime today is mobile-ami’s **agent** model (general, planning, lists, kids stories, …).  
**North star** is the same **organ vocabulary** as AMI glass/keep:

| id | Pocket default | Job |
|----|----------------|-----|
| **corespace** | ON | Time, quick door, device self |
| **markdown** | ON | Personal lists; household lists via sync tags |
| **neighbors** | ON | Mesh client to glass/keep; presence |
| **keeper** | ON (thin) | Battery, OTA, pair status, doctor light |
| **hearth** | ON (thin) | Family coordination **client** (SoR on keep) |
| **courier** | ON | Capture inbox → flush to keep/glass when linked |
| **teacher** | thin / off | Parent may open teacher tools; child primary is AMI-Kids |
| **ward** | status only | “Home protected?” from keep — no local firewall admin |
| **builder** | OFF | Use keep/desk glass |
| **forge** | OFF | Consume promoted skills only |
| **media** | optional | On-device playback later |

### Entry

- Default → corespace or courier (“quick capture”)  
- Parent mode → hearth/keeper/kids-pair tools  
- Never expose keep root or ward mutate on pocket

## Sync

| Peer | Pocket role |
|------|-------------|
| AMI-Stronghold | Client; pull posture + household skills; push courier + progress |
| AMI glass | Peer on LAN; shared household markdown/hearth |
| AMI-Kids | **Parent pair authority** — enroll, revoke, policy push, locate |

**Never sync:** secrets, full audio vault default, pre-promote drafts

## Crons (pocket)

- reminder tick when awake  
- courier flush on LAN/VPN  
- neighbors announce when radio up  
- keeper battery/thermal  
- kids pair heartbeat when parenting  
- no nightly GPU forge  

## Models / compute

- On-device 1B–3B class when SoC allows; else keep offload  
- STT tiny/base · small TTS  
- Optional accel (Hailo-class) for STT/vision assist — see ASSEMBLY  
- **Pi Zero–class** alone is a **thin display/badge**, not the phone-brain SKU

## Code truth vs this doc

Today: agents + hardware layer + optional neighbors mesh branch + vox bridge branch.  
This EXPERIENCE file steers **organ rename/align** and kids pairing without claiming those organs already exist as AMI Headspace packages on-device.

## Next code

See [docs/NEXT_EXPERIENCE.md](docs/NEXT_EXPERIENCE.md).
