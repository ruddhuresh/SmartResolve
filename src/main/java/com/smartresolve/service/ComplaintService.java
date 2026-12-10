package com.smartresolve.service;

import com.smartresolve.client.MlServiceClient;
import com.smartresolve.dto.ComplaintRequest;
import com.smartresolve.dto.StatusUpdateRequest;
import com.smartresolve.exception.ComplaintNotFoundException;
import com.smartresolve.model.Complaint;
import com.smartresolve.repository.ComplaintRepository;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class ComplaintService {

    private final ComplaintRepository complaintRepository;
    private final MlServiceClient mlServiceClient;

    public ComplaintService(ComplaintRepository complaintRepository,
                            MlServiceClient mlServiceClient) {
        this.complaintRepository = complaintRepository;
        this.mlServiceClient = mlServiceClient;
    }

    public Complaint createComplaint(ComplaintRequest request) {
        Complaint complaint = new Complaint();
        complaint.setCustomerName(request.getCustomerName().trim());
        complaint.setCustomerEmail(request.getCustomerEmail().trim());
        complaint.setComplaintText(request.getComplaintText().trim());

        mlServiceClient.predictCategory(complaint.getComplaintText())
                .ifPresent(complaint::setPredictedCategory);

        return complaintRepository.save(complaint);
    }

    public List<Complaint> getAllComplaints() {
        return complaintRepository.findAll(Sort.by(Sort.Direction.DESC, "createdAt"));
    }

    public Complaint getComplaintById(Long id) {
        return complaintRepository.findById(id)
                .orElseThrow(() -> new ComplaintNotFoundException(id));
    }

    public Complaint updateStatus(Long id, StatusUpdateRequest request) {
        Complaint complaint = getComplaintById(id);
        complaint.setStatus(request.getStatus());
        return complaintRepository.save(complaint);
    }

    public void deleteComplaint(Long id) {
        if (!complaintRepository.existsById(id)) {
            throw new ComplaintNotFoundException(id);
        }
        complaintRepository.deleteById(id);
    }
}