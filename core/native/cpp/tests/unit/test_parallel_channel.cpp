/**
 * Unit tests for Channel
 */

#include <gtest/gtest.h>
#include "../../parallel/channel.h"
#include "../../parallel/thread_pool.h"
#include <thread>
#include <vector>
#include <atomic>

using namespace zhar::parallel;

TEST(ChannelTest, BasicSendReceive) {
    Channel<int> channel(1); // Buffered channel
    
    ASSERT_TRUE(channel.send(42));
    auto result = channel.receive();
    
    ASSERT_TRUE(result.has_value());
    ASSERT_EQ(result.value(), 42);
}

TEST(ChannelTest, UnbufferedChannel) {
    Channel<int> channel(0); // Unbuffered
    
    std::atomic<bool> received(false);
    
    std::thread sender([&channel]() {
        channel.send(123);
    });
    
    std::thread receiver([&channel, &received]() {
        auto result = channel.receive();
        if (result.has_value()) {
            received = true;
        }
    });
    
    sender.join();
    receiver.join();
    
    ASSERT_TRUE(received.load());
}

TEST(ChannelTest, MultipleValues) {
    Channel<int> channel(10);
    
    for (int i = 0; i < 10; ++i) {
        channel.send(i);
    }
    
    for (int i = 0; i < 10; ++i) {
        auto result = channel.receive();
        ASSERT_TRUE(result.has_value());
        ASSERT_EQ(result.value(), i);
    }
}

TEST(ChannelTest, TryReceive) {
    Channel<int> channel(10);
    
    auto result = channel.try_receive();
    ASSERT_FALSE(result.has_value()); // Empty
    
    channel.send(42);
    result = channel.try_receive();
    ASSERT_TRUE(result.has_value());
    ASSERT_EQ(result.value(), 42);
}

TEST(ChannelTest, CloseChannel) {
    Channel<int> channel(10);
    
    channel.send(1);
    channel.send(2);
    channel.close();
    
    ASSERT_TRUE(channel.is_closed());
    
    // Should not be able to send after close
    ASSERT_FALSE(channel.send(3));
    
    // Should be able to receive remaining values
    auto result1 = channel.receive();
    ASSERT_TRUE(result1.has_value());
    ASSERT_EQ(result1.value(), 1);
    
    auto result2 = channel.receive();
    ASSERT_TRUE(result2.has_value());
    ASSERT_EQ(result2.value(), 2);
    
    // After empty, receive should return nullopt
    auto result3 = channel.receive();
    ASSERT_FALSE(result3.has_value());
}

TEST(ChannelTest, ProducerConsumer) {
    Channel<int> channel(5);
    std::atomic<int> consumed(0);
    
    // Producer
    auto producer = [&channel]() {
        for (int i = 0; i < 10; ++i) {
            channel.send(i);
        }
        channel.close();
    };
    
    // Consumer
    auto consumer = [&channel, &consumed]() {
        while (true) {
            auto result = channel.receive();
            if (!result.has_value()) {
                break; // Channel closed
            }
            consumed += result.value();
        }
    };
    
    std::thread prod_thread(producer);
    std::thread cons_thread(consumer);
    
    prod_thread.join();
    cons_thread.join();
    
    // Sum of 0..9 = 45
    ASSERT_EQ(consumed.load(), 45);
}

TEST(ChannelTest, Size) {
    Channel<int> channel(10);
    
    ASSERT_EQ(channel.size(), 0);
    
    channel.send(1);
    ASSERT_EQ(channel.size(), 1);
    
    channel.send(2);
    ASSERT_EQ(channel.size(), 2);
    
    channel.receive();
    ASSERT_EQ(channel.size(), 1);
}







