import SwiftUI

struct SignInView: View {
    @ObservedObject var viewModel: AuthViewModel
    @State private var email = ""
    @State private var password = ""
    @State private var rememberMe = false
    @State private var showPassword = false
    
    var body: some View {
        ZStack {
            Color(.systemGray6).ignoresSafeArea()
            ScrollView {
                VStack(spacing: 28) {
                    header
                    formCard
                    if let error = viewModel.errorMessage {
                        Text(error)
                            .foregroundColor(.red)
                            .font(.footnote)
                            .frame(maxWidth: .infinity, alignment: .leading)
                    }
                }
                .padding(.horizontal, 24)
                .padding(.top, 36)
                .padding(.bottom, 16)
            }
        }
        .navigationBarHidden(true)
        .onAppear {
            email = viewModel.email
            password = viewModel.password
        }
    }
    
    private var header: some View {
        VStack(spacing: 12) {
            HStack(spacing: 10) {
                ZStack {
                    Circle()
                        .fill(Color(red: 0.87, green: 0.98, blue: 0.34))
                        .frame(width: 38, height: 38)
                    Image(systemName: "triangle.fill")
                        .rotationEffect(.degrees(180))
                        .foregroundStyle(.black)
                }
                Text("Intellex")
                    .font(.subheadline.weight(.semibold))
                    .foregroundStyle(.secondary)
                Spacer()
            }
            
            VStack(spacing: 4) {
                Text("Welcome Back!")
                    .font(.system(size: 28, weight: .bold))
                Text("Sign in to continue exploring Intellex")
                    .font(.callout)
                    .foregroundStyle(.secondary)
                    .multilineTextAlignment(.center)
            }
            .frame(maxWidth: .infinity)
        }
    }
    
    private var formCard: some View {
        VStack(spacing: 16) {
            VStack(alignment: .leading, spacing: 12) {
                TextField("Email", text: $email)
                    .textInputAutocapitalization(.never)
                    .keyboardType(.emailAddress)
                    .autocorrectionDisabled()
                    .padding()
                    .background(RoundedRectangle(cornerRadius: 12).stroke(Color(.systemGray3)))
            }
            
            VStack(alignment: .leading, spacing: 12) {
                Text("Password")
                    .font(.subheadline.weight(.semibold))
                
                HStack {
                    Group {
                        if showPassword {
                            TextField("••••••••", text: $password)
                        } else {
                            SecureField("••••••••", text: $password)
                        }
                    }
                    .textInputAutocapitalization(.never)
                    .autocorrectionDisabled()
                    
                    Button {
                        withAnimation(.easeInOut(duration: 0.15)) {
                            showPassword.toggle()
                        }
                    } label: {
                        Image(systemName: showPassword ? "eye.slash" : "eye")
                            .foregroundStyle(.secondary)
                    }
                }
                .padding()
                .background(RoundedRectangle(cornerRadius: 12).stroke(Color(.systemGray3)))
            }
            
            HStack {
                Button {
                    rememberMe.toggle()
                } label: {
                    HStack(spacing: 8) {
                        Image(systemName: rememberMe ? "checkmark.square.fill" : "square")
                            .foregroundStyle(rememberMe ? .black : .secondary)
                        Text("Remember me")
                            .foregroundStyle(.primary)
                    }
                }
                .buttonStyle(.plain)
                
                Spacer()
                
                Button("Forgot Password?") {
                    // Placeholder hook
                }
                .font(.subheadline.weight(.semibold))
            }
            
            Button {
                viewModel.email = email.trimmingCharacters(in: .whitespacesAndNewlines)
                viewModel.password = password
                Task { await viewModel.login() }
            } label: {
                if viewModel.isLoading {
                    ProgressView()
                        .frame(maxWidth: .infinity)
                        .padding()
                } else {
                    Text("Sign in")
                        .font(.headline)
                        .foregroundStyle(.white)
                        .frame(maxWidth: .infinity)
                        .padding()
                }
            }
            .background(Color.black)
            .clipShape(RoundedRectangle(cornerRadius: 14, style: .continuous))
            
            HStack(spacing: 4) {
                Text("Don't have an account?")
                    .foregroundStyle(.secondary)
                    .font(.subheadline)
                
                NavigationLink(destination: SignUpView(viewModel: viewModel)) {
                    Text("Sign Up")
                        .foregroundStyle(.black)
                        .fontWeight(.semibold)
                        .font(.subheadline)
                }
            }
            .padding(.top, 8)
        }
        .padding(20)
        .background(
            RoundedRectangle(cornerRadius: 20, style: .continuous)
                .fill(.white)
        )
        .overlay(
            RoundedRectangle(cornerRadius: 20, style: .continuous)
                .stroke(Color(.systemGray4), lineWidth: 0.5)
        )
    }
}

