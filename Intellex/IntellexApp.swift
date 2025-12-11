//
//  IntellexApp.swift
//  Intellex
//
//  Created by isdp on 11/12/25.
//

import SwiftUI
import Combine

@main
struct IntellexApp: App {
    @StateObject private var appState = AppState()
    
    var body: some Scene {
        WindowGroup {
            ContentView()
                .environmentObject(appState)
        }
    }
}

/// Global app state (stores base URL, auth token, and shared view models).
final class AppState: ObservableObject {
    @AppStorage("apiBaseURL") var apiBaseURL: String = "http://localhost:8000"
    @AppStorage("authToken") var authToken: String = ""
    
    @Published private(set) var apiClient: APIClient = APIClient(baseURL: "")
    @Published private(set) var combinedViewModel: CombinedChatViewModel = CombinedChatViewModel(apiClient: APIClient(baseURL: ""))
    @Published private(set) var authViewModel: AuthViewModel = AuthViewModel(authService: AuthService(api: APIClient(baseURL: ""))) { _ in }
    
    init() {
        let client = APIClient(baseURL: apiBaseURL, authToken: authToken)
        apiClient = client
        combinedViewModel = CombinedChatViewModel(apiClient: client)
        combinedViewModel.logoutAction = { [weak self] in self?.logout() }
        authViewModel = AuthViewModel(authService: AuthService(api: client)) { [weak self] token in
            self?.setAuthToken(token)
        }
    }
    
    func setAuthToken(_ token: String) {
        authToken = token
        apiClient = APIClient(baseURL: apiBaseURL, authToken: token)
        combinedViewModel = CombinedChatViewModel(apiClient: apiClient)
        combinedViewModel.logoutAction = { [weak self] in self?.logout() }
        authViewModel = AuthViewModel(authService: AuthService(api: apiClient)) { [weak self] token in
            self?.setAuthToken(token)
        }
    }
    
    func logout() {
        setAuthToken("")
    }
    
    func updateBaseURL(_ newValue: String) {
        apiBaseURL = newValue
        apiClient = APIClient(baseURL: newValue, authToken: authToken)
        combinedViewModel = CombinedChatViewModel(apiClient: apiClient)
        combinedViewModel.logoutAction = { [weak self] in self?.logout() }
        authViewModel = AuthViewModel(authService: AuthService(api: apiClient)) { [weak self] token in
            self?.setAuthToken(token)
        }
    }
}
