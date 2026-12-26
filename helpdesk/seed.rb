# Creates the invented company in Chatwoot, or finds what is already there. start.py runs it inside Chatwoot's own
# container, puts INPUT in front of it, and reads the line that starts with RESULT. That line holds keys: never print it.
account = Account.find_or_create_by!(name: INPUT['company'])

person = lambda do |name, email, role, password|
  user = User.from_email(email) || User.new(name: name, email: email)
  unless user.persisted? && user.valid_password?(password)
    user.password = password
    user.skip_confirmation!
    user.save!
  end
  AccountUser.find_or_create_by!(account: account, user: user) { |member| member.role = role }
  user
end
staff = person.call('Sam Staff', INPUT['staff_email'], :administrator, INPUT['staff_password'])
# OpsAgent reads with this account's key (D-100). Nobody signs in as it, so nobody knows its password.
reader = User.from_email('reader@example.com') ||
         person.call('OpsAgent reader', 'reader@example.com', :agent, "Aa1!#{SecureRandom.hex(24)}")

inbox = account.inboxes.find_by(name: INPUT['inbox'])
unless inbox
  # hmac_mandatory: nobody gets in as a customer without the proof that the demo app's server makes.
  window = Channel::WebWidget.create!(account: account, website_url: 'http://localhost', hmac_mandatory: true)
  inbox = Inbox.create!(account: account, name: INPUT['inbox'], channel: window)
end
[staff, reader].each { |user| InboxMember.find_or_create_by!(inbox: inbox, user: user) }

bot = AgentBot.find_or_create_by!(account: account, name: 'OpsAgent')
bot.update!(outgoing_url: INPUT['notices_to'])
AgentBotInbox.find_or_create_by!(inbox: inbox) { |link| link.agent_bot = bot }

# Without this, Chatwoot shows its form for a first account instead of the sign-in page, to anyone who opens it.
Redis::Alfred.delete(Redis::Alfred::CHATWOOT_INSTALLATION_ONBOARDING)

puts "RESULT #{{
  CHATWOOT_ACCOUNT_ID: account.id,
  CHATWOOT_BOT_TOKEN: bot.access_token.token,
  CHATWOOT_BOT_SECRET: bot.secret,
  CHATWOOT_READER_TOKEN: reader.access_token.token,
  CHATWOOT_WEBSITE_TOKEN: inbox.channel.website_token,
  CHATWOOT_IDENTITY_SECRET: inbox.channel.hmac_token
}.to_json}"
