import SwiftUI
import Combine

struct AuthView: View {
    @ObservedObject var viewModel: AuthViewModel
    @State private var mode: Mode = .login
    
    enum Mode: String, CaseIterable {
        case login = "Login"
        case signup = "Sign Up"
    }
    
    var body: some View {
        VStack(spacing: 16) {
            Picker("Mode", selection: $mode) {
                ForEach(Mode.allCases, id: \.self) { m in
                    Text(m.rawValue).tag(m)
                }
            }
            .pickerStyle(.segmented)
            
            TextField("Email", text: $viewModel.email)
                .textInputAutocapitalization(.never)
                .keyboardType(.emailAddress)
                .autocorrectionDisabled()
                .padding()
                .background(Color(.secondarySystemBackground))
                .cornerRadius(8)
            
            SecureField("Password", text: $viewModel.password)
                .padding()
                .background(Color(.secondarySystemBackground))
                .cornerRadius(8)
            
            if let error = viewModel.errorMessage {
                Text(error)
                    .foregroundColor(.red)
                    .font(.footnote)
                    .frame(maxWidth: .infinity, alignment: .leading)
            }
            
            Button(action: submit) {
                if viewModel.isLoading {
                    ProgressView()
                } else {
                    Text(mode == .login ? "Login" : "Sign Up")
                        .frame(maxWidth: .infinity)
                }
            }
            .buttonStyle(.borderedProminent)
            .disabled(viewModel.isLoading)
        }
        .padding()
        .navigationTitle("Account")
    }
    
    private func submit() {
        Task {
            switch mode {
            case .login:
                await viewModel.login()
            case .signup:
                await viewModel.signup()
            }
        }
    }
}

