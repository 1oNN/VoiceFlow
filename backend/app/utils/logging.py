import queue

class LogBuffer:
    def __init__(self, max_chars=200_000):
        self.q = queue.Queue()
        self.lines = []
        self.max_chars = max_chars

    def log(self, *msg):
        line = " ".join(map(str, msg))
        self.q.put(line)

    def flush(self):
        flushed = []
        while True:
            try:
                line = self.q.get_nowait()
                self.lines.append(line + "\n")
                if sum(len(l) for l in self.lines) > self.max_chars:
                    self.lines = self.lines[-2000:]
                flushed.append(line)
            except queue.Empty:
                break
        return flushed

    def all_text(self):
        return "".join(self.lines)
