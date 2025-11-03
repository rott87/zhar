#!/usr/bin/env ruby
# frozen_string_literal: true
require 'json'
STDOUT.sync = true

AUTO_REQUIRE = {
  'Digest'    => 'digest',
  'Base64'    => 'base64',
  'Zlib'      => 'zlib',
  'CSV'       => 'csv',
  'Time'      => 'time',
  'Date'      => 'date',
  'URI'       => 'uri',
  'Net::HTTP' => 'net/http',
  'OpenSSL'   => 'openssl',
  'JSON'      => 'json',
  'YAML'      => 'yaml',
  'Set'       => 'set',
  'Pathname'  => 'pathname',
  'Socket'    => 'socket',
  'IPAddr'    => 'ipaddr',
  'Tempfile'  => 'tempfile'
}.freeze

def ensure_required(const_path)
  AUTO_REQUIRE.each do |key, lib|
    next unless const_path&.start_with?(key)
    begin
      Object.const_get(key.split('::').first)
    rescue NameError
      require lib
    else
      require lib unless $LOADED_FEATURES.any? { |f| f.end_with?("#{lib}.rb") }
    end
  end
end

def resolve_and_call(spec, args)
  if spec == 'eval'
    code = String(args[0])
    return eval(code)
  end
  if spec == 'require' || spec == 'Kernel.require'
    return require String(args[0])
  end

  m = spec.match(/\A(?:(?<ns>[\w:]+)(?<sep>::|\.|#))?(?<meth>\w+)\z/)
  raise "invalid method spec: #{spec}" unless m

  ns   = m[:ns]
  sep  = m[:sep]
  meth = m[:meth]

  ensure_required(ns) if ns

  case sep
  when '::', '.'
    target = ns ? Object.const_get(ns) : Object
    if target.respond_to?(meth)
      return target.public_send(meth, *Array(args))
    end
  when '#'
    raise 'receiver missing for instance method' unless args && args.size >= 1
    recv = args.shift
    return recv.public_send(meth, *Array(args))
  else
    return Kernel.public_send(meth, *Array(args)) if Kernel.respond_to?(meth)
  end

  raise "method not found: #{spec}"
end

while (line = STDIN.gets)
  line = line.strip
  next if line.empty?
  begin
    req    = JSON.parse(line)
    result = resolve_and_call(req['method'], req['args'])
    STDOUT.puts({ ok: true, result: result }.to_json)
  rescue Exception => e
    STDOUT.puts({ ok: false, error: "#{e.class}: #{e.message}" }.to_json)
  end
end
