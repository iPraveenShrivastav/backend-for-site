import Foundation

struct AuthService {
    private var api: APIClient
    
    init(api: APIClient) {
        self.api = api
    }
    
    func signup(email: String, password: String) async throws -> TokenResponse {
        try await api.signup(email: email, password: password)
    }
    
    func login(email: String, password: String) async throws -> TokenResponse {
        try await api.login(email: email, password: password)
    }
}

