// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

/// @title ElectionVault
/// @notice Stores hashed vote receipts for university elections without voter identity.
contract ElectionVault {
    struct ElectionData {
        uint256 totalVotes;
        bool isActive;
        bytes32[] voteHashes;
        mapping(bytes32 => bool) hashExists;
    }

    mapping(string => ElectionData) private elections;
    address public owner;

    event VoteCast(string indexed electionId, bytes32 voteHash, uint256 timestamp);
    event ElectionCreated(string indexed electionId);
    event ElectionClosed(string indexed electionId);

    modifier onlyOwner() {
        require(msg.sender == owner, "Only owner");
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    /// @notice Creates and activates a new election.
    /// @param electionId Unique election identifier.
    function createElection(string calldata electionId) external onlyOwner {
        ElectionData storage election = elections[electionId];
        require(!election.isActive && election.totalVotes == 0, "Election exists");
        election.isActive = true;
        emit ElectionCreated(electionId);
    }

    /// @notice Casts a hashed vote for an active election.
    /// @param electionId Election identifier.
    /// @param voteHash keccak256 hash of encrypted vote payload.
    function castVote(string calldata electionId, bytes32 voteHash) external {
        ElectionData storage election = elections[electionId];
        require(election.isActive, "Election not active");
        require(!election.hashExists[voteHash], "Duplicate vote hash");

        election.hashExists[voteHash] = true;
        election.voteHashes.push(voteHash);
        election.totalVotes += 1;

        emit VoteCast(electionId, voteHash, block.timestamp);
    }

    /// @notice Gets total votes stored for an election.
    /// @param electionId Election identifier.
    /// @return totalVotes Number of vote hashes recorded.
    function getTotalVotes(string calldata electionId) external view returns (uint256 totalVotes) {
        return elections[electionId].totalVotes;
    }

    /// @notice Verifies that a vote hash exists for an election.
    /// @param electionId Election identifier.
    /// @param voteHash Hash to verify.
    /// @return exists True if hash is present.
    function verifyVote(string calldata electionId, bytes32 voteHash) external view returns (bool exists) {
        return elections[electionId].hashExists[voteHash];
    }

    /// @notice Closes an election.
    /// @param electionId Election identifier.
    function closeElection(string calldata electionId) external onlyOwner {
        ElectionData storage election = elections[electionId];
        require(election.isActive, "Election already closed");
        election.isActive = false;
        emit ElectionClosed(electionId);
    }
}
