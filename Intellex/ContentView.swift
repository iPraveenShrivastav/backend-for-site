//
//  ContentView.swift
//  Intellex
//
//  Created by isdp on 11/12/25.
//

import SwiftUI

struct ContentView: View {
    @EnvironmentObject var appState: AppState
    @State private var showingSettings = false
    
    var body: some View {
        NavigationStack {
            if appState.authToken.isEmpty {
                SignInView(viewModel: appState.authViewModel)
            } else {
                CombinedChatView(viewModel: appState.combinedViewModel)
                    .hideKeyboardOnTap()
                    .navigationBarTitleDisplayMode(.inline)
                    .toolbar(.hidden, for: .navigationBar)
            }
        }
    }
}
