//
//  ChatService.swift
//  Intellex
//
//  Created by isdp on 11/12/25.
//

import Foundation

struct APIClient {
    var baseURL: String
    var authToken: String?
    private let session: URLSession
    
    init(baseURL: String, authToken: String? = nil, session: URLSession = .shared) {
        self.baseURL = baseURL
        self.authToken = authToken
        self.session = session
    }
    
    private func authorizedRequest(url: URL, method: String = "GET", contentType: String? = nil) -> URLRequest {
        var request = URLRequest(url: url)
        request.httpMethod = method
        if let contentType { request.setValue(contentType, forHTTPHeaderField: "Content-Type") }
        if let token = authToken, !token.isEmpty {
            request.setValue("Bearer \(token)", forHTTPHeaderField: "Authorization")
        }
        return request
    }
    
    // MARK: Auth
    func signup(email: String, password: String) async throws -> TokenResponse {
        let url = URL(string: "\(baseURL)/api/v1/auth/signup")!
        var request = authorizedRequest(url: url, method: "POST", contentType: "application/json")
        let body = ["email": email, "password": password]
        request.httpBody = try JSONSerialization.data(withJSONObject: body, options: [])
        let (data, response) = try await session.data(for: request)
        guard let http = response as? HTTPURLResponse, (200..<300).contains(http.statusCode) else {
            throw APIError.server(String(data: data, encoding: .utf8) ?? "Signup failed")
        }
        return try JSONDecoder().decode(TokenResponse.self, from: data)
    }
    
    func login(email: String, password: String) async throws -> TokenResponse {
        let url = URL(string: "\(baseURL)/api/v1/auth/login")!
        var request = authorizedRequest(url: url, method: "POST", contentType: "application/json")
        let body = ["email": email, "password": password]
        request.httpBody = try JSONSerialization.data(withJSONObject: body, options: [])
        let (data, response) = try await session.data(for: request)
        guard let http = response as? HTTPURLResponse, (200..<300).contains(http.statusCode) else {
            throw APIError.server(String(data: data, encoding: .utf8) ?? "Login failed")
        }
        return try JSONDecoder().decode(TokenResponse.self, from: data)
    }
    
    // MARK: Health
    func health() async throws -> Bool {
        let url = URL(string: "\(baseURL)/api/v1/health")!
        let request = authorizedRequest(url: url)
        let (data, response) = try await session.data(for: request)
        guard let http = response as? HTTPURLResponse, (200..<300).contains(http.statusCode) else {
            throw APIError.invalidResponse
        }
        return !data.isEmpty
    }
    
    // MARK: Upload
    func uploadDocument(fileURL: URL) async throws -> UploadResponse {
        let boundary = UUID().uuidString
        let url = URL(string: "\(baseURL)/api/v1/upload")!
        
        var request = authorizedRequest(url: url, method: "POST")
        request.setValue("multipart/form-data; boundary=\(boundary)", forHTTPHeaderField: "Content-Type")
        
        var body = Data()
        let filename = fileURL.lastPathComponent
        let mimeType = fileURL.pathExtension.lowercased() == "pdf" ? "application/pdf" : "text/plain"
        
        body.append("--\(boundary)\r\n")
        body.append("Content-Disposition: form-data; name=\"file\"; filename=\"\(filename)\"\r\n")
        body.append("Content-Type: \(mimeType)\r\n\r\n")
        body.append(try Data(contentsOf: fileURL))
        body.append("\r\n")
        body.append("--\(boundary)--\r\n")
        
        request.httpBody = body
        
        let (data, response) = try await session.data(for: request)
        guard let http = response as? HTTPURLResponse else { throw APIError.invalidResponse }
        guard (200..<300).contains(http.statusCode) else {
            let detail = String(data: data, encoding: .utf8) ?? "Upload failed"
            throw APIError.server(detail)
        }
        
        return try JSONDecoder().decode(UploadResponse.self, from: data)
    }
    
    // MARK: Chat
    func chat(query: String, history: [ChatMessage]) async throws -> ChatResponse {
        let url = URL(string: "\(baseURL)/api/v1/chat")!
        var request = authorizedRequest(url: url, method: "POST", contentType: "application/json")
        
        // Map history to backend schema
        let payload: [String: Any] = [
            "query": query,
            "chat_history": history.map { ["role": $0.role, "content": $0.content] }
        ]
        request.httpBody = try JSONSerialization.data(withJSONObject: payload, options: [])
        
        let (data, response) = try await session.data(for: request)
        guard let http = response as? HTTPURLResponse else { throw APIError.invalidResponse }
        guard (200..<300).contains(http.statusCode) else {
            if let detail = try? JSONDecoder().decode(ServerError.self, from: data) {
                throw APIError.server(detail.detail ?? "Server error")
            }
            let detail = String(data: data, encoding: .utf8) ?? "Server error"
            throw APIError.server(detail)
        }
        
        return try JSONDecoder().decode(ChatResponse.self, from: data)
    }
}

// MARK: - Errors
enum APIError: LocalizedError {
    case invalidResponse
    case server(String)
    
    var errorDescription: String? {
        switch self {
        case .invalidResponse:
            return "Invalid server response."
        case .server(let message):
            return message
        }
    }
}

struct ServerError: Codable {
    let detail: String?
}

// MARK: - Data append helper
private extension Data {
    mutating func append(_ string: String) {
        if let data = string.data(using: .utf8) {
            append(data)
        }
    }
}
