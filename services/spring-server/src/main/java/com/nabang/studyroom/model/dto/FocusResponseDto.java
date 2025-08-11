package com.nabang.studyroom.model.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;

import java.util.List;
import java.util.Map;

@Getter
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class FocusResponseDto {
    private Integer myFocusScore;
    private Map<String, Integer> participantFocusScores;

}
