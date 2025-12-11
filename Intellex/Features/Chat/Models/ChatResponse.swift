//
//  ChatResponse.swift
//  Intellex
//
//  Created by isdp on 11/12/25.
//

import Foundation

struct Citation: Identifiable, Codable, Equatable {
    let id = UUID()
    let source: String
    let chunk_id: String
    let text_excerpt: String
    let similarity_score: Double
}

struct ChatResponse: Codable, Equatable {
    let answer: String
    let citations: [Citation]
    let num_sources: Int
    let query: String
    let message: String?
}

struct UploadResponse: Codable {
    let message: String
    let filename: String
    let chunks_created: Int
    let total_chunks: Int
    let status: String
}

struct TokenResponse: Codable {
    let access_token: String
    let token_type: String
}
