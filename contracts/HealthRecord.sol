// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract HealthRecord {
    mapping(string => string) private patientRecords;

    function addRecord(string memory patient_id, string memory record_hash) public {
        patientRecords[patient_id] = record_hash;
    }

    function verifyRecord(string memory patient_id) public view returns (string memory) {
        return patientRecords[patient_id];
    }
}