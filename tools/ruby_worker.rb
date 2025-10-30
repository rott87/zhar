#!/usr/bin/env ruby
# Минимален JSON-RPC мост за ЖАР (Ruby).
# Чете JSON от STDIN: {"cmd":"require","path":"json"} | {"cmd":"bundle","groups":["default"]} |
#                     {"method":"Module::method","args":[...]}
# Връща {"ok":true,"result":...} или {"ok":false,"error":"..."}.
require 'json'
$stdout.sync = true
$stdin.sync  = true

def to_jsonable(x)
  case x
  when String, Numeric, TrueClass, FalseClass, NilClass
    x
  when Array
    x.map { |e| to_jsonable(e) }
  when Hash
    x.transform_values { |v| to_jsonable(v) }
  else
    x.respond_to?(:to_h) ? to_jsonable(x.to_h) : x.to_s
  end
end

while (line = STDIN.gets)
  begin
    req = JSON.parse(line)
  rescue => e
    puts({ok:false, error:"invalid json: #{e.message}"}.to_json)
    next
  end

  begin
    if req['cmd'] == 'require'
      path = req['path']
      raise "missing path" unless path && !path.empty?
      require path
      puts({ok:true}.to_json)
      next
    elsif req['cmd'] == 'bundle'
      groups = req['groups'] || []
      begin
        require 'bundler/setup'
        if groups.is_a?(Array) && !groups.empty?
          require 'bundler'
          Bundler.require(*groups.map(&:to_sym))
        else
          require 'bundler'
          Bundler.require
        end
        puts({ok:true}.to_json)
      rescue => e
        puts({ok:false, error:"bundler: #{e.message}"}.to_json)
      end
      next
    end

    mname = req['method']
    args  = req['args'] || []
    raise "no method" unless mname && mname.is_a?(String)

    if mname.include?('::')
      parts = mname.split('::')
      meth  = parts.pop
      ctx   = parts.reduce(Object) { |acc, n| acc.const_get(n) }
      raise "method not found: #{mname}" unless ctx.respond_to?(meth)
      res = ctx.send(meth.to_sym, *args)
    else
      if Kernel.respond_to?(mname)
        res = Kernel.send(mname.to_sym, *args)
      else
        res = Object.send(mname.to_sym, *args) # може да гръмне => rescue по-долу
      end
    end

    puts({ok:true, result: to_jsonable(res)}.to_json)
  rescue => e
    puts({ok:false, error:e.message}.to_json)
  end
end
