package com.nabang.studyroom.model.repository;

import com.nabang.studyroom.model.entity.Study;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface StudyRepository extends JpaRepository<Study, Long> {
    List<Study> findByTitleContainingIgnoreCase(String keyword);

}
