import Foundation
import Combine
import SwiftUI

@MainActor
final class AuthViewModel: ObservableObject {
    @Published var email: String = ""
    @Published var password: String = ""
    @Published var isLoading: Bool = false
    @Published var errorMessage: String?
    
    private let authService: AuthService
    private let onAuthSuccess: (String) -> Void
    
    init(authService: AuthService, onAuthSuccess: @escaping (String) -> Void) {
        self.authService = authService
        self.onAuthSuccess = onAuthSuccess
    }
    
    func signup() async {
        await authenticate(action: .signup)
    }
    
    func login() async {
        await authenticate(action: .login)
    }
    
    private enum Action { case signup, login }
    
    private func authenticate(action: Action) async {
        guard !email.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty,
              !password.isEmpty else {
            errorMessage = "Email and password are required."
            return
        }
        isLoading = true
        errorMessage = nil
        defer { isLoading = false }
        
        do {
            let tokenResponse: TokenResponse
            switch action {
            case .signup:
                tokenResponse = try await authService.signup(email: email, password: password)
            case .login:
                tokenResponse = try await authService.login(email: email, password: password)
            }
            onAuthSuccess(tokenResponse.access_token)
        } catch {
            errorMessage = error.localizedDescription
        }
    }
}

