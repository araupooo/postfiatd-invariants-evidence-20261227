# Case index: transaction invariant checks synthetic model

Passed 54/54. Digest (SHA-256, full): `fb81744b377b8a9eee620391b74eb75cfa5a41251b391d848560fe7c22b2028d`.
Model does not execute postfiatd; see REPORT.md method and limitations.

| ID | Stage | Case | Expected | Observed | Result |
|---|---|---|---|---|---|
| FEE01 | fee | fee below authorized | `True` | `True` | PASS |
| FEE02 | fee | fee equals authorized | `True` | `True` | PASS |
| FEE03 | fee | fee above authorized | `False` | `False` | PASS |
| FEE04 | fee | negative fee | `False` | `False` | PASS |
| FEE05 | fee | fee equals INITIAL_XRP | `False` | `False` | PASS |
| FEE06 | fee | zero fee, zero authorized | `True` | `True` | PASS |
| XNC01 | xrp-not-created | net destruction equals fee | `True` | `True` | PASS |
| XNC02 | xrp-not-created | net creation | `False` | `False` | PASS |
| XNC03 | xrp-not-created | destruction exceeds fee | `False` | `False` | PASS |
| XNC04 | xrp-not-created | destruction below fee | `False` | `False` | PASS |
| XNC05 | xrp-not-created | zero net, zero fee | `True` | `True` | PASS |
| BAL01 | balance | ordinary native balance | `True` | `True` | PASS |
| BAL02 | balance | zero balance allowed | `True` | `True` | PASS |
| BAL03 | balance | negative balance | `False` | `False` | PASS |
| BAL04 | balance | balance above INITIAL_XRP | `False` | `False` | PASS |
| BAL05 | balance | non-native balance on account root | `False` | `False` | PASS |
| OFF01 | offer | XRP for IOU | `True` | `True` | PASS |
| OFF02 | offer | IOU for XRP | `True` | `True` | PASS |
| OFF03 | offer | XRP for XRP | `False` | `False` | PASS |
| OFF04 | offer | negative taker pays | `False` | `False` | PASS |
| OFF05 | offer | negative taker gets | `False` | `False` | PASS |
| ESC01 | escrow | positive XRP escrow | `True` | `True` | PASS |
| ESC02 | escrow | zero XRP escrow | `False` | `False` | PASS |
| ESC03 | escrow | negative XRP escrow | `False` | `False` | PASS |
| ESC04 | escrow | escrow at INITIAL_XRP | `False` | `False` | PASS |
| DEL01 | account-delete | no deletion, ordinary tx | `True` | `True` | PASS |
| DEL02 | account-delete | deletion by ordinary tx | `False` | `False` | PASS |
| DEL03 | account-delete | must-delete succeeds, one deleted | `True` | `True` | PASS |
| DEL04 | account-delete | must-delete succeeds, none deleted | `False` | `False` | PASS |
| DEL05 | account-delete | must-delete succeeds, two deleted | `False` | `False` | PASS |
| DEL06 | account-delete | may-delete succeeds, one deleted | `True` | `True` | PASS |
| DEL07 | account-delete | must-delete tec result, one deleted | `False` | `False` | PASS |
| TYP01 | entry-type | same type before and after | `True` | `True` | PASS |
| TYP02 | entry-type | type changes in place | `False` | `False` | PASS |
| TYP03 | entry-type | invalid type added | `False` | `False` | PASS |
| TRU01 | trust-line | single IOU trust line | `True` | `True` | PASS |
| TRU02 | trust-line | single XRP trust line | `False` | `False` | PASS |
| TRU03 | trust-line | XRP line visited before IOU line | `True` | `True` | PASS |
| TRU04 | trust-line | IOU line visited before XRP line | `False` | `False` | PASS |
| DEP01 | deep-freeze | deep freeze with freeze | `True` | `True` | PASS |
| DEP02 | deep-freeze | low deep freeze without freeze | `False` | `False` | PASS |
| DEP03 | deep-freeze | bad line visited before clean line | `True` | `True` | PASS |
| AGG01 | aggregate | all finalizers pass | `('tesSUCCESS', 24)` | `('tesSUCCESS', 24)` | PASS |
| AGG02 | aggregate | first finalizer fails, rest still run | `('tecINVARIANT_FAILED', 24)` | `('tecINVARIANT_FAILED', 24)` | PASS |
| AGG03 | aggregate | tec claim result, one failure | `('tecINVARIANT_FAILED', 2)` | `('tecINVARIANT_FAILED', 2)` | PASS |
| AGG04 | aggregate | exception inside invariant check | `('tecINVARIANT_FAILED', 2)` | `('tecINVARIANT_FAILED', 2)` | PASS |
| CON01 | consequence | first failure from tesSUCCESS | `'tecINVARIANT_FAILED'` | `'tecINVARIANT_FAILED'` | PASS |
| CON02 | consequence | failure on fee-only retry | `'tefINVARIANT_FAILED'` | `'tefINVARIANT_FAILED'` | PASS |
| CON03 | consequence | failure already tef | `'tefINVARIANT_FAILED'` | `'tefINVARIANT_FAILED'` | PASS |
| CON04 | consequence | clean first pass applies | `('tesSUCCESS', True)` | `('tesSUCCESS', True)` | PASS |
| CON05 | consequence | first fail, fee-only retry passes, tec stands | `('tecINVARIANT_FAILED', True)` | `('tecINVARIANT_FAILED', True)` | PASS |
| CON06 | consequence | first fail, fee-only retry fails | `('tefINVARIANT_FAILED', False)` | `('tefINVARIANT_FAILED', False)` | PASS |
| CON07 | consequence | reset itself returns tec claim, recheck passes | `('tecINVARIANT_FAILED', True)` | `('tecINVARIANT_FAILED', True)` | PASS |
| CON08 | consequence | reset returns tef, no recheck, not applied | `('tefINTERNAL', False)` | `('tefINTERNAL', False)` | PASS |
