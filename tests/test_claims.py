import pytest
from app.domain.entities.claim import Claim, ClaimStatus
from app.domain.entities.item import Item, ItemType, ItemStatus
from datetime import datetime


def test_claim_creation():
    claim = Claim(
        id=None,
        item_id=1,
        claimant_id=2,
        message="This is my lost item"
    )
    
    assert claim.item_id == 1
    assert claim.claimant_id == 2
    assert claim.status == ClaimStatus.PENDING
    assert claim.message == "This is my lost item"


def test_claim_status_transitions():
    claim = Claim(
        id=1,
        item_id=1,
        claimant_id=2,
        status=ClaimStatus.PENDING
    )
    
    assert claim.status == ClaimStatus.PENDING
    
    claim.status = ClaimStatus.APPROVED
    assert claim.status == ClaimStatus.APPROVED
    assert claim.verified_at is None
    
    claim.status = ClaimStatus.REJECTED
    assert claim.status == ClaimStatus.REJECTED


def test_claim_with_verification():
    claim = Claim(
        id=1,
        item_id=1,
        claimant_id=2,
        status=ClaimStatus.APPROVED,
        verified_at=datetime.utcnow()
    )
    
    assert claim.status == ClaimStatus.APPROVED
    assert claim.verified_at is not None


def test_claim_message_optional():
    claim_with_message = Claim(
        id=None,
        item_id=1,
        claimant_id=2,
        message="I can provide proof of ownership"
    )
    
    claim_without_message = Claim(
        id=None,
        item_id=2,
        claimant_id=3
    )
    
    assert claim_with_message.message == "I can provide proof of ownership"
    assert claim_without_message.message is None
